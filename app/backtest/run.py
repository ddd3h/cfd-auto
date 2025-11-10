from __future__ import annotations

import argparse
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

from app.data.ohlcv import OHLCVSpec, generate_synth_ohlcv, save_parquet
from app.features.indicators import build_feature_frame
from app.labeling.labels import fwd_return_sign
from app.models.baseline import train_baseline, load_model, predict_proba_all
from app.models.decision import decide_actions_from_proba
from app.utils.config import load_config, data_dir


def simulate_pnl(
    returns: pd.Series,
    target_pos: pd.Series,
    spread_bp: float = 2.0,
    slippage_bps: float = 5.0,
) -> pd.DataFrame:
    """Position-based simulator with costs only on position change.

    - `target_pos` in {-1, 0, 1} is applied at bar open; PnL accrues on next close.
    - Transaction cost charged when position changes (enter/exit/flip).
    """
    cost_per_change = (spread_bp + slippage_bps) / 10000.0
    pos = target_pos.shift(1).fillna(0)  # hold from previous decision
    gross = returns * pos
    change = pos.diff().abs().fillna(pos.abs())
    # Charge cost on any change proportionally to change size (0->1 =1, 1->-1 =2, etc.)
    costs = change * cost_per_change
    net = gross - costs
    equity = (1 + net.fillna(0)).cumprod()
    trades = (change > 0).astype(int)
    return pd.DataFrame({"pos": pos, "gross": gross, "costs": costs, "net": net, "equity": equity, "trades": trades})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--symbol", default="JP225")
    parser.add_argument("--freq", default="60min")
    args = parser.parse_args()

    cfg = load_config()
    end = datetime.utcnow()
    start = end - timedelta(days=120)
    df = generate_synth_ohlcv(OHLCVSpec(symbol=args.symbol, start=start, end=end, freq=args.freq))
    save_parquet(df, args.symbol, f"{args.freq}_{start.date()}_{end.date()}")

    feats = build_feature_frame(df)
    # Prevent leakage by lagging features
    feats = feats.shift(1)
    labels = fwd_return_sign(df["close"], horizon=1)
    dataset = feats.dropna().join(labels.rename("label")).dropna()

    split = int(len(dataset) * 0.7)
    train = dataset.iloc[:split]
    test = dataset.iloc[split:]

    art = train_baseline(train.drop(columns=["label"]), train["label"])
    model = load_model(art.model_path)
    proba_all = predict_proba_all(model, test.drop(columns=["label"]))
    signal = decide_actions_from_proba(proba_all, classes=list(proba_all.columns), min_conf=0.55, abstain_margin=0.05)

    ret = df["close"].pct_change().reindex(signal.index)
    bp = float(cfg.spread_model.params.get("bp", 2))
    sl = float(cfg.slippage.get("bps", 5))
    pnl = simulate_pnl(ret, signal, spread_bp=bp, slippage_bps=sl)

    outdir = data_dir() / "backtest"
    outdir.mkdir(parents=True, exist_ok=True)
    pnl.to_csv(outdir / "pnl.csv")
    signal.to_csv(outdir / "signals.csv")
    print("Backtest complete. Saved to /data/backtest")


if __name__ == "__main__":
    main()
