from __future__ import annotations

from datetime import datetime
import pandas as pd
import pytz


def to_tz(dt: datetime, tz: str) -> datetime:
    return dt.astimezone(pytz.timezone(tz))


def now_tz(tz: str) -> datetime:
    return to_tz(datetime.utcnow().replace(tzinfo=pytz.utc), tz)


def floor_to_bar(ts: pd.Timestamp, freq: str) -> pd.Timestamp:
    return ts.floor(freq)
