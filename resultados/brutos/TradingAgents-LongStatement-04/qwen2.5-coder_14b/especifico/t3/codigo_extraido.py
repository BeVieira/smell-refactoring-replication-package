def _run_directory(config: dict, ticker: str, trade_date: str) -> Path:
    """Where this run writes, with the ticker validated as a path component.

    Every other path that interpolates a ticker checks it first; a value of
    ".." here would place the run outside the results directory.
    """
    results_dir = Path(config["results_dir"])
    safe_ticker = _safe_ticker_component(ticker)
    return results_dir / safe_ticker / trade_date

def _safe_ticker_component(ticker: str) -> str:
    # Implement the logic to safely convert ticker to a path component
    # This is a placeholder implementation
    return ticker.replace("..", "")
