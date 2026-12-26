from datetime import datetime

def get_stock(symbol: str, start_date: str, end_date: str) -> str:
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
    end_dt = datetime.strptime(end_date, "%Y-%m-%d")

    outputsize = "compact" if (datetime.now() - start_dt).days < 30 else "full"

    params = {
        "symbol": symbol,
        "outputsize": outputsize,
        "datatype": "csv",
    }

    response = _make_api_request("TIME_SERIES_DAILY_ADJUSTED", params)

    return _filter_csv_by_date_range(response, start_dt, end_dt)

def _filter_csv_by_date_range(csv_string: str, start_dt: datetime, end_dt: datetime) -> str:
    """
    Filters a CSV string by date range.

    Args:
        csv_string: The CSV string to filter.
        start_dt: The start date.
        end_dt: The end date.

    Returns:
        The filtered CSV string.
    """

    lines = csv_string.splitlines()
    filtered_lines = [line for line in lines[1:] if start_dt <= datetime.strptime(line.split(",")[0], "%Y-%m-%d") <= end_dt]
    return "\n".join(filtered_lines)
