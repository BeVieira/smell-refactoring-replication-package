DEFAULT_LOOKBACK_DAYS = 30
MAX_ROWS = 10

def get_macro_data(
    indicator: str,
    as_of_date: str,
    look_back_days: int | None = None,
) -> str:
    if look_back_days is None:
        look_back_days = DEFAULT_LOOKBACK_DAYS

    # ... (rest of the code remains the same)
