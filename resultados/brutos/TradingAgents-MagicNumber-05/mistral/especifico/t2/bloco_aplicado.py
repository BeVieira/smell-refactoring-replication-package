@tool
def get_verified_market_snapshot(
    symbol: Annotated[str, InjectedState("company_of_interest")],
    curr_date: Annotated[str, "the current trading date, YYYY-mm-dd"],
    look_back_days: Annotated[
        int, "number of recent trading rows to include for sanity-checking"
    ] = 30,
    trade_date: Annotated[str, InjectedState("trade_date")] = "",
) -> str:
    def _get_verified_market_snapshot(symbol, as_of_date, look_back_days):
        try:
            return build_verified_market_snapshot(symbol, as_of_date, look_back_days)
        except VendorUnavailableError as exc:
            return vendor_unavailable("get_verified_market_snapshot", exc)
        except NoMarketDataError as exc:
            return no_data_available(exc)

    return _get_verified_market_snapshot(symbol, as_of(curr_date, trade_date), look_back_days)
