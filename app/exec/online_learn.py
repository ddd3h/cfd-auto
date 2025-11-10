from __future__ import annotations

from datetime import datetime, timedelta
import time
import numpy as np
import pandas as pd

from app.data.ohlcv import OHLCVSpec, generate_synth_ohlcv
from app.features.indicators import build_feature_frame
from app.labeling.labels import fwd_return_sign
from app.models.online import init_online_model, load_online_model, save_online_model
from app.models.decision import decide_actions_from_proba
from app.utils.config import data_dir


def stream_bars(df: pd.DataFrame, delay: float = 0.2):
    for ts, row in df.iterrows():
        yield ts, row
        time.sleep(delay)


def main():
    # Build a recent synthetic stream
    end = datetime.utcnow()
    start = end - timedelta(hours=12)
    raw = generate_synth_ohlcv(OHLCVSpec(symbol="JP225", start=start, end=end, freq="3min"), seed=123)

    # Prepare containers
    hist = pd.DataFrame(columns=raw.columns)
    try:
        model = load_online_model()
    except Exception:
        model = init_online_model()

    log_path = data_dir() / "online" / "learn_log.csv"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "w") as f:
        f.write("ts,action,ret,proba_-1,proba_0,proba_1,equity\n")

    equity = 1.0
    last_pos = 0
    for ts, row in stream_bars(raw, delay=0.0):
        hist.loc[ts] = row
        feats = build_feature_frame(hist).shift(1).dropna()
        if len(feats) == 0:
            continue
        X = feats.iloc[[-1]]
        # Online model may have fewer features; align columns
        try:
            proba_arr = model.predict_proba(X)
            classes = list(model.classes_)
            proba = pd.DataFrame(proba_arr, index=X.index, columns=classes)
        except Exception:
            # If feature mismatch, re-init model using current feature dimension via a warm-up
            model = init_online_model()
            proba_arr = model.predict_proba(np.zeros((1, 1)))
            classes = list(model.classes_)
            proba = pd.DataFrame(np.tile([1/3,1/3,1/3], (1,1)), index=X.index, columns=classes)

        action = int(decide_actions_from_proba(proba, classes=classes).iloc[-1])

        # Hypothetical next-bar outcome for training and equity simulation
        if len(hist) >= 2:
            ret = hist["close"].pct_change().iloc[-1]
        else:
            ret = 0.0

        equity *= (1 + ret * last_pos)
        last_pos = action  # adopt new action as position for next step only in learning mode

        # Online training target = realized sign of next change
        y = np.sign(ret)
        y = int(1 if y > 0 else (-1 if y < 0 else 0))
        try:
            model.partial_fit(X.values, np.array([y]))
        except Exception:
            # If dim mismatch, re-init with current X dim through a dummy warm-up
            tmp = init_online_model()
            tmp.partial_fit(np.zeros((1, X.shape[1])), np.array([0]))
            model = tmp
            model.partial_fit(X.values, np.array([y]))

        save_online_model(model)
        with open(log_path, "a") as f:
            p = {c: proba.iloc[-1].get(c, np.nan) for c in [-1, 0, 1]}
            f.write(f"{ts},{action},{ret},{p.get(-1, np.nan)},{p.get(0, np.nan)},{p.get(1, np.nan)},{equity}\n")

    print(f"Learning mode finished. Log: {log_path}")


if __name__ == "__main__":
    main()

