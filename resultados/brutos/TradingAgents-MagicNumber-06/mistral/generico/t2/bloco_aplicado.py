from datetime import datetime, timedelta
from typing import Dict

DAYS_THRESHOLD = 100

def days_between(start_date, today):
    return (today - start_date).days

def _get_outputsize(start_date, today) -> str:
    days_from_today_to_start = days_between(start_date, today)
    return "compact" if days_from_today_to_start < DAYS_THRESHOLD else "full"

def get_stock(
    symbol: str,
    start_date: str,
    end_date: str
) -> str:
    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    today = datetime.now()

    params = {
        "symbol": symbol,
        "outputsize": _get_outputsize(start_dt, today),
        "datatype": "csv",
    }

    response = _make_api_request("TIME_SERIES_DAILY_ADJUSTED", params)
    return _filter_csv_by_date_range(response, start_date, end_date)
