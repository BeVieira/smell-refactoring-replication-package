def _assert_ohlcv_not_stale(
    data: pd.DataFrame,
    as_of_date: str,
    symbol: str,
    canonical: str | None = None,
    *,
    max_stale_days: int = MAX_OHLCV_STALE_DAYS,
) -> None:
    requested = pd.to_datetime(as_of_date, errors="coerce")
    if pd.isna(requested):
        return

    requested = requested.normalize()

    dates = _coerce_ohlcv_dates(data)
    if dates.empty:
        return

    latest = dates.max().normalize()
    stale_days = (requested - latest).days

    if stale_days > max_stale_days:
        symbol_canonical = canonical if canonical else symbol
        error_message = f"latest row is {latest.date()}, {stale_days} days before the " \
                        f"requested {requested.date()} (stale) — refusing to use it"
        raise NoMarketDataError(symbol, symbol_canonical, error_message)
