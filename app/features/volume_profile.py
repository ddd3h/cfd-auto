from __future__ import annotations

import numpy as np
import pandas as pd


def _poc_from_hist(counts: np.ndarray, bin_edges: np.ndarray) -> float:
    if counts.size == 0:
        return np.nan
    idx = int(np.argmax(counts))
    # return bin center
    return float((bin_edges[idx] + bin_edges[idx + 1]) / 2.0)


def pvp_features(df: pd.DataFrame, lookback: int = 200, bins: int = 50) -> pd.DataFrame:
    """Compute simple price-by-volume features over a rolling window.

    - POC (Point of Control): price level with the highest volume concentration
    - dist_to_poc: (close - poc) / close
    - hhi: Herfindahl-Hirschman index over volume profile (concentration)

    Notes:
    - Approximates price levels per bar using HLC3 = (high+low+close)/3.
    - Requires a 'volume' column; if missing or empty, returns NaNs.
    - No future leakage when used with a subsequent shift(1) in pipelines.
    """
    required = {"high", "low", "close", "volume"}
    if not required.issubset(df.columns):
        # Create empty frame with NaNs
        return pd.DataFrame(index=df.index, columns=["pvp_poc", "pvp_dist_to_poc", "pvp_hhi"], dtype=float)

    price = (df["high"] + df["low"] + df["close"]) / 3.0
    vol = df["volume"].fillna(0.0).values

    n = len(df)
    poc = np.full(n, np.nan, dtype=float)
    dist = np.full(n, np.nan, dtype=float)
    hhi = np.full(n, np.nan, dtype=float)

    prices = price.values
    closes = df["close"].values

    for i in range(lookback - 1, n):
        start = i - lookback + 1
        p = prices[start : i + 1]
        w = vol[start : i + 1]
        if np.all(w == 0):
            continue
        lo = float(np.min(p))
        hi = float(np.max(p))
        if not np.isfinite(lo) or not np.isfinite(hi) or hi <= lo:
            continue
        counts, bin_edges = np.histogram(p, bins=bins, range=(lo, hi), weights=w)
        if counts.sum() <= 0:
            continue
        poc_price = _poc_from_hist(counts, bin_edges)
        poc[i] = poc_price
        dist[i] = (closes[i] - poc_price) / closes[i] if closes[i] != 0 else np.nan
        # HHI: sum of squared normalized weights
        probs = counts / counts.sum()
        hhi[i] = float(np.sum(probs ** 2))

    out = pd.DataFrame({
        "pvp_poc": poc,
        "pvp_dist_to_poc": dist,
        "pvp_hhi": hhi,
    }, index=df.index)
    return out

