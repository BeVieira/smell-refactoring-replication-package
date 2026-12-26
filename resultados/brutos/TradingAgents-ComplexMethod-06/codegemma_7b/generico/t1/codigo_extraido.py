from pathlib import Path
from typing import Callable

from trading_agents_graph import TradingAgentsGraph
from backtest_result import BacktestResult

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
    """
    Runs a backtest with the given parameters.

    Args:
        tickers: A list of tickers to backtest.
        dates: A list of dates to backtest.
        config: A dictionary of configuration parameters.
        asset_type: The asset type to backtest.
        portfolio: The portfolio to use.
        selected_analysts: The analysts to use.
        run_id: The ID of the run.
        progress: A callback function to report progress.

    Returns:
        A BacktestResult object.
    """

    # Create a new run directory if necessary.
    runs = Path(config["results_dir"]) / "backtest"
    if run_id:
        run_id = safe_ticker_component(run_id)
        (runs / run_id).mkdir(parents=True, exist_ok=True)
    else:
        run_id = _new_run(runs)
    run_dir = runs / run_id
    run_config = {**config, "results_dir": str(run_dir),
                  "memory_log_path": str(run_dir / "trading_memory.md")}

    # Create a new TradingAgentsGraph object.
    graph = TradingAgentsGraph(selected_analysts, config=run_config)

    # Create a new BacktestResult object.
    result = BacktestResult(run_id=run_id, log_path=Path(run_config["memory_log_path"]))

    # Determine which cells need to be run.
    done = {(e["ticker"], e["date"]) for e in graph.memory_log.load_entries()}
    cells = [(ticker, date) for ticker in tickers for date in dates]
    todo = [cell for cell in cells if cell not in done]

    # Run the cells.
    result.skipped = len(cells) - len(todo)
    for index, (ticker, date) in enumerate(todo, 1):
        if progress:
            progress(index, len(todo), ticker, date)
        try:
            graph.propagate(ticker, date, asset_type, portfolio=portfolio)
            result.cells_run += 1
        except Exception as exc:
            logger.warning("Backtest cell %s %s failed: %s", ticker, date, exc)
            result.failures.append((ticker, date, str(exc)))

    # Settle the pending cells.
    for ticker in tickers:
        try:
            settlement = graph.settle_pending(ticker)
            result.settlement_failures.extend(
                (failed_ticker, f"{date}: {reason}")
                for failed_ticker, date, reason in settlement.failed
            )
        except Exception as exc:
            logger.warning("Settling %s failed: %s", ticker, exc)
            result.settlement_failures.append((ticker, str(exc)))

    return result
