from __future__ import annotations

from datetime import datetime, timedelta
import pandas as pd

from app.data.ohlcv import OHLCVSpec, generate_synth_ohlcv
from app.features.indicators import build_feature_frame
from app.exec.broker_mock import PaperBroker, Order
from app.utils.config import load_config


def main():
    cfg = load_config()
    symbol = cfg.assets[0]["symbol"]
    end = datetime.utcnow()
    start = end - timedelta(days=7)
    df = generate_synth_ohlcv(OHLCVSpec(symbol=symbol, start=start, end=end, freq="60min"))
    feats = build_feature_frame(df).shift(1).dropna()
    # simple rule: ema12 > ema26 go long
    sig = (feats["ema_12"] > feats["ema_26"]).astype(int).diff().fillna(0)
    # generate orders at crossover points
    broker = PaperBroker()
    for ts, val in sig.items():
        if val == 1:
            broker.place(Order(ts=ts.to_pydatetime(), symbol=symbol, side="buy", qty=1.0, price=float(df.loc[ts, "close"])) )
        elif val == -1:
            broker.place(Order(ts=ts.to_pydatetime(), symbol=symbol, side="sell", qty=1.0, price=float(df.loc[ts, "close"])) )
    print("Paper trading log written to /data/paper/fills.csv")


if __name__ == "__main__":
    main()

