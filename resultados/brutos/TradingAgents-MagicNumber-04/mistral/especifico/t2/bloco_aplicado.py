@tool
def get_indicators(
    symbol: Annotated[str, InjectedState("company_of_interest")],
    indicator: Annotated[str, "technical indicator to get the analysis and report of"],
    curr_date: Annotated[str, "The current trading date you are trading on, YYYY-mm-dd"],
    look_back_days: Annotated[int, "how many days to look back"] = 30,
    trade_date: Annotated[str, InjectedState("trade_date")] = "",
) -> str:
    curr_date = as_of(curr_date, trade_date)
    indicators = set(indicator.split(",")) if indicator else set()
    results = set()

    def process_indicator(indicator):
        try:
            results.add(route_to_vendor("get_indicators", symbol, str(indicator), curr_date, look_back_days))
        except ValueError as e:
            results.add(str(e))

    for ind in indicators:
        process_indicator(ind)

    return "\n\n".join(results)
