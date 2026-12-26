from typing import Callable, List, Dict, Optional, Tuple
from pathlib import Path
from collections import defaultdict

def safe_ticker_component(run_id: str) -> str:
    # Implement the logic to validate and sanitize the run_id
    pass

def _new_run(runs: Path) -> str:
    # Implement the logic to generate a new run ID
    pass

class BacktestResult:
    def __init__(self, run_id: str, log_path: Path):
        self.run_id = run_id
        self.log_path = log_path
        self.cells_run = 0
        self.failures = []
        self.settlement_failures = []
        self.skipped = 0

class TradingAgentsGraph:
    def __init__(self, selected_analysts: Tuple[str, ...], config: Dict):
        self.selected_analysts = selected_analysts
        self.config = config
        self.memory_log = MemoryLog(config["memory_log_path"])

    def propagate(self, ticker: str, date: str, asset_type: str, portfolio=None):
        # Implement the logic to propagate
        pass

    def settle_pending(self, ticker: str):
        # Implement the logic to settle pending
        pass

class MemoryLog:
    def __init__(self, log_path: str):
        self.log_path = log_path

    def load_entries(self):
        # Implement the logic to load entries
        pass

def run_backtest(
    tickers: List[str],
    dates: List[str],
    config: Dict,
    asset_type: str = "stock",
    portfolio=None,
    selected_analysts=("market", "social", "news", "fundamentals"),
    run_id: Optional[str] = None,
    progress: Optional[Callable[[int, int, str, str], None]] = None,
) -> BacktestResult:
    runs = Path(config["results_dir"]) / "backtest"
    if run_id:
        run_id = safe_ticker_component(run_id)
        (runs / run_id).mkdir(parents=True, exist_ok=True)
    else:
        run_id = _new_run(runs)
    run_dir = runs / run_id
    run_config = {**config, "results_dir": str(run_dir), "memory_log_path": str(run_dir / "trading_memory.md")}

    graph = TradingAgentsGraph(selected_analysts, config=run_config)
    result = BacktestResult(run_id=run_id, log_path=Path(run_config["memory_log_path"]))
    done = {(e["ticker"], e["date"]) for e in graph.memory_log.load_entries()}

    tickers, dates = list(dict.fromkeys(tickers)), list(dict.fromkeys(dates))
    cells = [(ticker, date) for ticker in tickers for date in dates]
    todo = [cell for cell in cells if cell not in done]
    result.skipped = len(cells) - len(todo)

    def process_cells():
        for index, (ticker, date) in enumerate(todo, 1):
            if progress:
                progress(index, len(todo), ticker, date)
            try:
                graph.propagate(ticker, date, asset_type, portfolio=portfolio)
                result.cells_run += 1
            except Exception as exc:
                logger.warning("Backtest cell %s %s failed: %s", ticker, date, exc)
                result.failures.append((ticker, date, str(exc)))

    def process_settlement():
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

    process_cells()
    process_settlement()
    return result
