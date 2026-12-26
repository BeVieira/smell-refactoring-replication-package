def _run_directory(config: dict, ticker: str, trade_date: str) -> Path:
    results_dir = Path(config["results_dir"])
    ticker_component = safe_ticker_component(ticker)
    return results_dir / ticker_component / trade_date

def safe_ticker_component(ticker: str) -> str:
    if ticker == "..":
        raise ValueError("Ticker cannot be '..'")
    return ticker
