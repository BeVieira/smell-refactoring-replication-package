def _run_directory(config: dict, ticker: str, trade_date: str) -> Path:
    """Where this run writes, with the ticker validated as a path component.

    Every other path that interpolates a ticker checks it first; a value of
    ".." here would place the run outside the results directory.
    """
    results_dir = Path(config["results_dir"])
    validated_ticker = safe_ticker_component(ticker)
    return results_dir / validated_ticker / trade_date

def safe_ticker_component(ticker: str) -> str:
    # Implement the logic to validate and sanitize the ticker component
    # This is a placeholder implementation
    if ticker == "..":
        raise ValueError("Invalid ticker component")
    return ticker
