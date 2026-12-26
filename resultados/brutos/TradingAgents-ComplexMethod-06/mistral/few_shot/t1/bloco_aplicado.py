def _get_run_dir(run_id, runs):
    if run_id:
        run_id = safe_ticker_component(run_id)
        return runs / run_id
    return _new_run(runs)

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
    run_dir = _get_run_dir(run_id, Path(config["results_dir"]) / "backtest")
    run_config = {**config, "results_dir": str(run_dir),
                  "memory_log_path": str(run_dir / "trading_memory.md")}

    graph = TradingAgentsGraph(selected_analysts, config=run_config)
    result = BacktestResult(run_id=run_id, log_path=Path(run_config["memory_log_path"]))
    done = {(e["ticker"], e["date"]) for e in graph.memory_log.load_entries()}

    cells = [(ticker, date) for ticker in tickers for date in dates]
    done_cells = set(done)
    todo = [cell for cell in cells if cell not in done_cells]
    result.skipped = len(cells) - len(todo)

    for index, (ticker, date) in enumerate(todo, 1):
        if progress:
            progress(index, len(todo), ticker, date)
        try:
            graph.propagate(ticker, date, asset_type, portfolio=portfolio)
            result.cells_run += 1
        except Exception as exc:  # one unreachable vendor must not end the sweep
            logger.warning("Backtest cell %s %s failed: %s", ticker, date, exc)
            result.failures.append((ticker, date, str(exc)))

    settlement_failures = []
    for ticker in tickers:
        try:
            settlement = graph.settle_pending(ticker)
            settlement_failures.extend(
                (failed_ticker, f"{date}: {reason}")
                for failed_ticker, date, reason in settlement.failed
            )
        except Exception as exc:  # reflection calls an LLM; one failure is not the sweep's
            logger.warning("Settling %s failed: %s", ticker, exc)
            settlement_failures.append((ticker, str(exc)))
    result.settlement_failures.extend(settlement_failures)
    return result
