from typing import Annotated
from datetime import timedelta

class LookbackDays:
    def __init__(self, days: int):
        self.days = days

@tool
def get_verified_market_snapshot(
    symbol: Annotated[str, InjectedState("company_of_interest")],
    curr_date: Annotated[str, "the current trading date, YYYY-mm-dd"],
    look_back: Annotated[LookbackDays, "number of recent trading rows to include for sanity-checking"] = LookbackDays(30),
    trade_date: Annotated[str, InjectedState("trade_date")] = "",
) -> str:
    def _get_verified_market_snapshot(symbol, as_of_date, lookback):
        try:
            return build_verified_market_snapshot(symbol, as_of_date, lookback.days)
        except VendorUnavailableError as exc:
            return vendor_unavailable("get_verified_market_snapshot", exc)
        except NoMarketDataError as exc:
            return no_data_available(exc)

    return _get_verified_market_snapshot(symbol, as_of(curr_date, trade_date), look_back)
