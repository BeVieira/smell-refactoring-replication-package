from pathlib import Path
from typing import List, Dict, Union, Callable
import logging
from collections import defaultdict

class BacktestConfig:
    def __init__(self, results_dir: str, **kwargs):
        self.results_dir = Path(results_dir)
        self.config = kwargs

    def get_run_config(self, run_id: Union[str, None]):
        if run_id:
            run_id = safe_ticker_component(run_id)
            run_dir = self.results_dir / run_id
            return BacktestConfig(str(run_dir), **self.config, results_dir=str(run_dir))
        return self

    def _get_memory_log_path(self):
        return self.results_dir / "trading_memory.md"

class TradingAgentsGraph:
    def __init__(self, selected_analysts: tuple, config: BacktestConfig):
        self.selected_analysts = selected_analysts
        self.graph = defaultdict(lambda: defaultdict(lambda: defaultdict(str, {})))
        self.memory_log = MemoryLog(config._get_memory_log_path())

    def propagate(self, ticker: str, date: str, asset_type: str, portfolio=None):
        cell_key = (ticker, date)
        if cell_key not in self.graph[asset_type]:
            self.graph[asset_type][cell_key] = {}
        if portfolio:
            self.graph[asset_type][cell_key]["portfolio"] = portfolio
        self.memory_log.save_entry(cell_key, self.graph[asset_type][cell_key])

    def settle_pending(self, ticker: str):
        pending = self.memory_log.load_pending(ticker)
        if pending:
            settlement = Settlement(ticker, pending)
            self.memory_log.save_settlement(settlement)
            return settlement
        return Settlement(ticker, {})

class MemoryLog:
    def __init__(self, path: Path):
        self.path = path

    def load_entries(self):
        entries = defaultdict(list)
        with self.path.open("r") as f:
            for line in f:
                cell_key, data = line.strip().split("\t")
                entries[cell_key].append(data)
        return entries

    def save_entry(self, cell_key: tuple, data: Dict):
        with self.path.open("a") as f:
            f.write(f"{cell_key}\t{data}\n")

    def load_pending(self, ticker: str):
        pending = defaultdict(list)
        for cell_key, data in self.load_entries().items():
            if ticker == cell_key[0]:
                pending[cell_key[1]] = data
        return pending

class Settlement:
    def __init__(self, ticker: str, pending: Dict):
        self.ticker = ticker
        self.pending = pending
        self.failed = []

    def __repr__(self):
        return f"Settlement({self.ticker}, {self.pending}, {self.failed})"

def safe_ticker_component(component: Union[str, Path]):
    if isinstance(component, Path):
        return component.name
    return component

def _new_run(runs: Path):
    run_id = 1
    while runs / f"backtest_{run_id}".with_suffix(""):
        run_id += 1
    return f"backtest_{run_id}"

def run_backtest(
    tickers: List[str],
    dates: List[str],
    config: BacktestConfig,
    asset_type: str = "stock",
    portfolio=None,
    selected_analysts=("market", "social", "news", "fundamentals"),
    run_id: Union[str, None] = None,
    progress: Callable[[int, int, str, str], None] | None = None,
) -> BacktestResult:
    graph = TradingAgentsGraph(selected_analysts, config)
    result = BacktestResult(run_id=run_id, log_path=config._get_memory_log_path())
    done = {(e["ticker"], e["date"]) for e in graph.memory_log.load_entries()}

    cells = [(ticker, date) for ticker in tickers for date in dates]
    todo = [cell for cell in cells if cell not in done]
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

    for ticker in tickers:
        try:
            settlement = graph.settle_pending(ticker)
            result.settlement_failures.extend(
                (failed_ticker, f"{date}: {reason}")
                for failed_ticker, date, reason in settlement.failed
            )
        except Exception as exc:  # reflection calls an LLM; one failure is not the sweep's
            logger.warning("Settling %s failed: %s", ticker, exc)
            result.settlement_failures.append((ticker, str(exc)))
    return result
