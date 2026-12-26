from typing import Optional
import pandas as pd
from datetime import datetime, timedelta

class StaleOHLCVError(Exception):
    def __init__(self, symbol: str, canonical: Optional[str], message: str):
        super().__init__(message)
        self.symbol = symbol
        self.canonical = canonical

def _assert_ohlcv_not_stale(
    data: pd.DataFrame,
    as_of_date: str,
    symbol: str,
    canonical: Optional[str] = None,
    max_stale_days: int = MAX_OHLCV_STALE_DAYS,
) -> None:
    if not data or data.empty:
        return

    requested = pd.to_datetime(as_of_date, errors="coerce")
    if pd.isna(requested):
        return

    dates = _coerce_ohlcv_dates(data)
    if dates.empty:
        return

    latest = dates.max()
    stale_days = (requested - latest).days
    if stale_days > max_stale_days:
        error_message = _get_stale_error_message(requested, latest, stale_days)
        raise StaleOHLCVError(symbol, canonical, error_message)

def _get_stale_error_message(requested: datetime, latest: datetime, stale_days: int) -> str:
        return f"latest row is {latest.date()}, " \
               f"{stale_days} days before the " \
               f"requested {requested.date()} (stale) — refusing to use it"

def _coerce_ohlcv_dates(data: pd.DataFrame) -> pd.Series:
    return data.index.map(pd.to_datetime)
