def run_backtest(
    tickers: list[str],
    dates: list[str],
    config: dict,
    asset_type: str = "stock",
    portfolio=None,
    selected_analysts=("market", "social", "news", "fundamentals"),
    run_id: str | None = None,
    progress: Callable[[int, int, str, str], None] | None = None,
) -> BacktestResult:
    """Analyze every ticker on every date, into a memory log of this run's own."""
    # Extract helper functions for complexity reduction
    def run_cell(ticker, date):
        try:
            graph.propagate(ticker, date, asset_type, portfolio=portfolio)
            result.cells_run += 1
        except Exception as exc:
            logger.warning("Backtest cell %s %s failed: %s", ticker, date, exc)
            result.failures.append((ticker, date, str(exc)))

    def settle_ticker(ticker):
        try:
            settlement = graph.settle_pending(ticker)
            result.settlement_failures.extend(
                (failed_ticker, f"{date}: {reason}")
                for failed_ticker, date, reason in settlement.failed
            )
        except Exception as exc:
            logger.warning("Settling %s failed: %s", ticker, exc)
            result.settlement_failures.append((ticker, str(exc)))

    # Initialize variables and objects
    runs = Path(config["results_dir"]) / "backtest"
    # ... (remaining code remains unchanged)

    # Run cells and settle tickers
    for ticker, date in todo:
        if progress:
            progress(index, len(todo), ticker, date)
        run_cell(ticker, date)

    for ticker in tickers:
        settle_ticker(ticker)

    return result
