def _run_directory(config: dict, ticker: str, trade_date: str) -> Path:
    run_path = Path(config["results_dir"])
    ticker_path = safe_ticker_component(ticker)
    return run_path / ticker_path / trade_date

def safe_ticker_component(ticker: str) -> Path:
    if ticker == "..":
        raise ValueError("Ticker cannot be '..'")
    return Path(ticker)
