from typing import Annotated, List, Dict
from collections import defaultdict
from dataclasses import asdict
from functools import reduce
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

class LookBackDays:
    DEFAULT_VALUE = 30

    def __init__(self, value=DEFAULT_VALUE):
        self.value = value

class TechnicalIndicator:
    def __init__(self, symbol: str, look_back_days: LookBackDays=LookBackDays()):
        self.symbol = symbol
        self.look_back_days = look_back_days

    def get_indicators(self, indicators: List[str]):
        curr_date = as_of(datetime.now().strftime("%Y-%m-%d"), self.trade_date)
        results = defaultdict(list)

        for ind in indicators:
            try:
                results[ind] = route_to_vendor("get_indicators", self.symbol, ind, curr_date, self.look_back_days.value)
            except ValueError as e:
                results[ind] = str(e)

        return {k: "\n\n".join(v) for k, v in results.items()}

@tool
def get_indicators(
    symbol: Annotated[str, InjectedState("company_of_interest")],
    indicator: Annotated[str, "technical indicator to get the analysis and report of"],
    curr_date: Annotated[str, "The current trading date you are trading on, YYYY-mm-dd"],
    trade_date: Annotated[str, InjectedState("trade_date")] = "",
    look_back_days: Annotated[LookBackDays, "Number of days to look back for the technical indicators."] = LookBackDays()
) -> Annotated[Dict[str, str], "A formatted dataframe containing the technical indicators for the instrument and indicator."]:
    return TechnicalIndicator(symbol, look_back_days).get_indicators([indicator])
