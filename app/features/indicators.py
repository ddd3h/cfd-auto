from __future__ import annotations

import pandas as pd
import numpy as np

from .volume_profile import pvp_features


def ema(s: pd.Series, span: int) -> pd.Series:
    return s.ewm(span=span, adjust=False).mean()


def sma(s: pd.Series, window: int) -> pd.Series:
    return s.rolling(window).mean()


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    up = delta.clip(lower=0)
    down = -delta.clip(upper=0)
    roll_up = up.ewm(alpha=1 / period, adjust=False).mean()
    roll_down = down.ewm(alpha=1 / period, adjust=False).mean()
    rs = roll_up / (roll_down + 1e-12)
    rsi = 100 - (100 / (1 + rs))
    return rsi


def macd(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
    ema_fast = ema(close, fast)
    ema_slow = ema(close, slow)
    macd_line = ema_fast - ema_slow
    signal_line = ema(macd_line, signal)
    hist = macd_line - signal_line
    return pd.DataFrame({"macd": macd_line, "macd_signal": signal_line, "macd_hist": hist})


def atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    prev_close = close.shift(1)
    tr = pd.concat([
        high - low,
        (high - prev_close).abs(),
        (low - prev_close).abs(),
    ], axis=1).max(axis=1)
    return tr.rolling(period).mean()


def build_feature_frame(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(index=df.index)
    # Core MAs (for 3min or any timeframe)
    out["sma_5"] = sma(df["close"], 5)
    out["sma_25"] = sma(df["close"], 25)
    out["sma_75"] = sma(df["close"], 75)
    # EMA set kept for backward-compat and momentum
    out["ema_12"] = ema(df["close"], 12)
    out["ema_26"] = ema(df["close"], 26)
    # RSI/MACD/ATR
    out["rsi_14"] = rsi(df["close"], 14)
    macd_df = macd(df["close"]) 
    out = out.join(macd_df)
    out["atr_14"] = atr(df["high"], df["low"], df["close"], 14)
    # Volume features if available
    if "volume" in df.columns:
        vol = df["volume"].fillna(0.0)
        out["vol_z_20"] = (vol - vol.rolling(20).mean()) / (vol.rolling(20).std(ddof=0) + 1e-9)
        # Price-by-Volume profile features (rolling ~200 bars window)
        pvp = pvp_features(df, lookback=200, bins=50)
        out = out.join(pvp)
    out = out.ffill().bfill()
    return out
