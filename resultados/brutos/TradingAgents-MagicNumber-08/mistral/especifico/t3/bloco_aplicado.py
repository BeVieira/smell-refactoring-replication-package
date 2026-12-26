def get_macro_data(indicator, as_of_date, look_back_days=None):
    LOOKBACK_DAYS = DEFAULT_LOOKBACK_DAYS if look_back_days is None else look_back_days

    def _get_look_back_days():
        return LOOKBACK_DAYS

    # ... (the rest of the code remains the same)
