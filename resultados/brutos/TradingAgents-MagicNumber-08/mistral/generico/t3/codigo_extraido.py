from datetime import timedelta, datetime
from typing import Optional

DEFAULT_LOOKBACK_DAYS = 365
MAX_ROWS = 10
LOOKBACK_DAYS_KEY = 'look_back_days'
LOOKBACK_DAYS_DEFAULT = str(DEFAULT_LOOKBACK_DAYS)

def _fred_today() -> str:
    return datetime.now().strftime("%Y-%m-%d")

def _resolve_series_id(indicator: str) -> str:
    # Your custom series resolution logic here
    pass

def get_macro_data(
    indicator: str,
    as_of_date: str,
    look_back_days: Optional[int] = None,
) -> str:
    look_back_days = look_back_days if look_back_days is not None else DEFAULT_LOOKBACK_DAYS

    end_dt = datetime.strptime(as_of_date, "%Y-%m-%d")
    start_date = (end_dt - timedelta(days=look_back_days)).strftime("%Y-%m-%d")

    # ... (rest of the code remains the same)
