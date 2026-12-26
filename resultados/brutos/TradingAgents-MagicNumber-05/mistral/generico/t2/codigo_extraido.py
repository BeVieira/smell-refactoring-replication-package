from typing import Annotated, Optional
from exceptions import VendorUnavailableError, NoMarketDataError
from functools import wraps
from dataclasses import dataclass

class Tool:
    def __init__(self, vendor):
        self.vendor = vendor

    def __call__(self, func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except VendorUnavailableError as exc:
                return self.vendor_unavailable("get_verified_market_snapshot", exc)
            except NoMarketDataError as exc:
                return self.no_data_available(exc)
        return wrapper

@dataclass
class LookbackParams:
    look_back_days: int

def as_of(date: str, trade_date: Optional[str] = ""):
    return trade_date or date

@Tool(vendor="market_data_api")
def get_verified_market_snapshot(
    symbol: Annotated[str, InjectedState("company_of_interest")],
    curr_date: Annotated[str, "the current trading date, YYYY-mm-dd"],
    lookback_params: Annotated[LookbackParams, "parameters for lookback"] = LookbackParams(30),
    trade_date: Annotated[str, InjectedState("trade_date")] = "",
) -> str:
    return build_verified_market_snapshot(symbol, as_of(curr_date, trade_date), lookback_params)

def build_verified_market_snapshot(symbol: str, as_of_date: str, lookback_params: LookbackParams) -> str:
    # Your implementation here
    pass

def vendor_unavailable(function_name: str, exception: VendorUnavailableError) -> str:
    return f"{function_name} failed due to vendor unavailability: {exception}"

def no_data_available(exception: NoMarketDataError) -> str:
    return f"No market data available for {exception}"
