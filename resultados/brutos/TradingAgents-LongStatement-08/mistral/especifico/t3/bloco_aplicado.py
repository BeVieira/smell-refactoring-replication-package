def _assert_ohlcv_not_stale(
    data: pd.DataFrame,
    as_of_date: str,
    symbol: str,
    canonical: str | None = None,
    *,
    max_stale_days: int = MAX_OHLCV_STALE_DAYS,
) -> None:
    if not data or data.empty:
        return

    requested = pd.to_datetime(as_of_date, errors="coerce")
    if pd.isna(requested):
        return

    requested = requested.normalize()

    dates = _coerce_ohlcv_dates(data)
    if dates.empty:
        return

    latest = dates.max().normalize()
    stale_days = _get_stale_days(requested, latest)

    if stale_days > max_stale_days:
        raise NoMarketDataError(
            symbol,
            canonical,
            f"latest row is {latest.date()}, "
            f"{stale_days} days before the "
            f"requested {requested.date()} (stale) — refusing to use it"
        )

def _get_stale_days(requested: pd.Timestamp, latest: pd.Timestamp) -> int:
        return (requested - latest).days

def _get_stale_days_message(requested: pd.Timestamp, latest: pd.Timestamp) -> str:
    return f"latest row is {latest.date()}, " \
           f"{abs((requested - latest).days)} days before the " \
           f"requested {requested.date()} (stale) — refusing to use it"
