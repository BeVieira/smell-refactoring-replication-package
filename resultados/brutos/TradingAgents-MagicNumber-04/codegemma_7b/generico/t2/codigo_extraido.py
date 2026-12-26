from typing import Annotated, List

class TechnicalIndicatorAnalyzer:
    DEFAULT_LOOK_BACK_DAYS = 30

    def __init__(self, technical_indicators_vendor):
        self.technical_indicators_vendor = technical_indicators_vendor

    def get_indicators(
        self,
        symbol: Annotated[str, InjectedState("company_of_interest")],
        indicators: Annotated[List[str], "technical indicators to get the analysis and report of"],
        curr_date: Annotated[str, "The current trading date you are trading on, YYYY-mm-dd"],
        look_back_days: Annotated[int, "how many days to look back"] = DEFAULT_LOOK_BACK_DAYS,
        trade_date: Annotated[str, InjectedState("trade_date")] = "",
    ) -> str:
        """
        Retrieve technical indicators for the instrument under analysis.
        Args:
            indicators (List[str]): A list of technical indicator names, e.g. ['rsi', 'macd']
            curr_date (str): The current trading date you are trading on, YYYY-mm-dd
            look_back_days (int): How many days to look back, default is 30
        Returns:
            str: A formatted dataframe containing the technical indicators for the instrument and indicators.
        """
        curr_date = as_of(curr_date, trade_date)
        results = []
        for indicator in indicators:
            try:
                results.append(
                    self.technical_indicators_vendor.get_indicators(symbol, indicator, curr_date, look_back_days)
                )
            except ValueError as e:
                results.append(str(e))
        return "\n\n".join(results)

