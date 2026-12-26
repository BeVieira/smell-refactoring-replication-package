from typing import Annotated

from market_snapshot import build_verified_market_snapshot
from market_snapshot.exceptions import NoMarketDataError, VendorUnavailableError
from market_snapshot.utils import as_of, vendor_unavailable, no_data_available

DEFAULT_LOOK_BACK_DAYS = 30

@tool
def get_verified_market_snapshot(
    symbol: Annotated[str, InjectedState("company_of_interest")],
    curr_date: Annotated[str, "the current trading date, YYYY-mm-dd"],
    look_back_days: Annotated[
        int, "number of recent trading rows to include for sanity-checking"
    ] = DEFAULT_LOOK_BACK_DAYS,
    trade_date: Annotated[str, InjectedState("trade_date")] = "",
) -> str:
    """Deterministic verification snapshot for exact market-data claims."""
    try:
        return build_verified_market_snapshot(symbol, as_of(curr_date, trade_date), look_back_days)
    except VendorUnavailableError as exc:
        return vendor_unavailable("get_verified_market_snapshot", exc)
    except NoMarketDataError as exc:
        return no_data_available(exc)

