def _run_directory(config: dict, ticker: str, trade_date: str) -> Path:
    """Where this run writes, with the ticker validated as a path component.

    Every other path that interpolates a ticker checks it first; a value of
    ".." here would place the run outside the results directory.
    """
    results_dir = Path(config["results_dir"])
    ticker_component = safe_ticker_component(ticker)
    return results_dir.joinpath(ticker_component, trade_date.replace("-", "_"))
