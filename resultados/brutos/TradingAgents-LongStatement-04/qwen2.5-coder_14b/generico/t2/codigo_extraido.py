from pathlib import Path

def _run_directory(config: dict, ticker: str, trade_date: str) -> Path:
    """Where this run writes, with the ticker validated as a path component.

    Every other path that interpolates a ticker checks it first; a value of
    ".." here would place the run outside the results directory.
    """
    def safe_ticker_component(ticker: str) -> str:
        if ticker == "..":
            raise ValueError("Ticker cannot be '..'")
        return ticker.replace("/", "_").replace("\\", "_")

    results_dir = Path(config["results_dir"])
    safe_ticker = safe_ticker_component(ticker)
    return results_dir / safe_ticker / trade_date
