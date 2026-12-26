from datetime import datetime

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
    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    today = datetime.now()

    outputsize = _determine_outputsize(start_dt, today)

    params = {
        "symbol": symbol,
        "outputsize": outputsize,
        "datatype": "csv",
    }

    response = _make_api_request("TIME_SERIES_DAILY_ADJUSTED", params)

    return _filter_csv_by_date_range(response, start_date, end_date)

def _determine_outputsize(start_dt: datetime, today: datetime) -> str:
    days_from_today_to_start = (today - start_dt).days
    return "compact" if days_from_today_to_start < _DAYS_THRESHOLD else "full"

_DAYS_THRESHOLD = 100

def _make_api_request(endpoint: str, params: dict) -> str:
    # Placeholder for actual API request logic
    pass

def _filter_csv_by_date_range(csv_data: str, start_date: str, end_date: str) -> str:
    # Placeholder for actual CSV filtering logic
    pass
