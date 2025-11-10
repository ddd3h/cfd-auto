from __future__ import annotations

import pandas as pd


def fwd_return_sign(close: pd.Series, horizon: int = 1) -> pd.Series:
    ret = close.shift(-horizon) / close - 1.0
    return ret.apply(lambda x: 1 if x > 0 else (-1 if x < 0 else 0))


def triple_barrier_labels(close: pd.Series, atr: pd.Series, up_mult: float = 2.0, dn_mult: float = 2.0, max_h: int = 24) -> pd.Series:
    # Simplified version for MVP
    up = close + up_mult * atr
    dn = close - dn_mult * atr
    labels = pd.Series(index=close.index, dtype=int)
    for i, ts in enumerate(close.index):
        if i + 1 >= len(close):
            labels.iloc[i] = 0
            continue
        end = min(i + max_h, len(close) - 1)
        path = close.iloc[i + 1 : end + 1]
        if (path >= up.iloc[i]).any():
            labels.iloc[i] = 1
        elif (path <= dn.iloc[i]).any():
            labels.iloc[i] = -1
        else:
            labels.iloc[i] = 0
    return labels

