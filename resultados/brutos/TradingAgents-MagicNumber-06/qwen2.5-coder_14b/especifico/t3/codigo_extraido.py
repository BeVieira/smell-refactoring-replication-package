def get_stock(
    symbol: str,
    start_date: str,
    end_date: str
) -> str:
    """
    Returns raw daily OHLCV values, adjusted close values, and historical split/dividend events
    filtered to the specified date range.

    Args:
        symbol: The name of the equity. For example: symbol=IBM
        start_date: Start date in yyyy-mm-dd format
        end_date: End date in yyyy-mm-dd format

    Returns:
        CSV string containing the daily adjusted time series data filtered to the date range.
    """
    def is_within_latest_days(start_date: str, threshold_days: int) -> bool:
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        today = datetime.now()
        days_from_today_to_start = (today - start_dt).days
        return days_from_today_to_start < threshold_days

    def get_latest_days_threshold() -> int:
        return 100

    LATEST_DAYS_THRESHOLD = get_latest_days_threshold()

    outputsize = "compact" if is_within_latest_days(start_date, LATEST_DAYS_THRESHOLD) else "full"

    params = {
        "symbol": symbol,
        "outputsize": outputsize,
        "datatype": "csv",
    }

    response = _make_api_request("TIME_SERIES_DAILY_ADJUSTED", params)

    return _filter_csv_by_date_range(response, start_date, end_date)
