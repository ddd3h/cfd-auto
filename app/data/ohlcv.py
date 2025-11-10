from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import numpy as np
import pandas as pd
from pathlib import Path

from app.utils.config import data_dir


@dataclass
class OHLCVSpec:
    symbol: str
    start: datetime
    end: datetime
    freq: str  # '30min' or '60min'


def generate_synth_ohlcv(spec: OHLCVSpec, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    idx = pd.date_range(spec.start, spec.end, freq=spec.freq, inclusive="left", tz="UTC")
    steps = rng.normal(0, 0.5, size=len(idx))
    price = 100 + np.cumsum(steps)
    close = pd.Series(price, index=idx)
    high = close.rolling(2).max().fillna(close)
    low = close.rolling(2).min().fillna(close)
    open_ = close.shift(1).fillna(close)
    vol = np.abs(steps) * 10 + 10
    df = pd.DataFrame({
        "open": open_.values,
        "high": high.values,
        "low": low.values,
        "close": close.values,
        "volume": vol,
    }, index=idx)
    return df


def save_parquet(df: pd.DataFrame, symbol: str, name: str) -> Path:
    outdir = data_dir() / "raw" / symbol
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / f"{name}.parquet"
    df.to_parquet(path)
    return path

