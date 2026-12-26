import pandas as pd

def _assert_ohlcv_not_stale(
    data: pd.DataFrame,
    as_of_date: str,
    symbol: str,
    canonical: str | None = None,
    *,
    max_stale_days: int = MAX_OHLCV_STALE_DAYS,
) -> None:
    """Reject OHLCV whose latest row is far older than as_of_date.

    Raises NoMarketDataError (with a stale-specific detail) so the router treats
    it like any other "no usable data from this vendor" — try the next vendor,
    then emit one clear unavailable signal. Empty frames are left to the
    caller's existing no-data handling; this guards only the dangerous case of
    present-but-stale rows (a vendor returning a year-old frame that would
    otherwise feed wrong prices to the agent, #1021).
    """
    if data is None or data.empty:
        return

    requested_date = _parse_and_normalize_date(as_of_date)
    if pd.isna(requested_date):
        return

    dates = _coerce_ohlcv_dates(data)
    if dates.empty:
        return

    latest_date = dates.max().normalize()
    stale_days = (requested_date - latest_date).days

    if stale_days > max_stale_days:
        raise NoMarketDataError(
            symbol,
            canonical,
            _create_stale_error_message(latest_date, requested_date, stale_days),
        )

def _parse_and_normalize_date(date_str: str) -> pd.Timestamp:
    return pd.to_datetime(date_str, errors="coerce").normalize()

def _coerce_ohlcv_dates(data: pd.DataFrame) -> pd.Series:
    # Assuming the DataFrame has a 'date' column with OHLCV data
    return pd.to_datetime(data['date'], errors="coerce")

def _create_stale_error_message(latest_date: pd.Timestamp, requested_date: pd.Timestamp, stale_days: int) -> str:
    return (
        f"latest row is {latest_date.date()}, {stale_days} days before the "
        f"requested {requested_date.date()} (stale) — refusing to use it"
    )
