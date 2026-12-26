from typing import Union, List, Dict, Optional
from pathlib import Path

class BacktestSummary:
    def __init__(self, resolved: int, pending: int, by_rating: Dict[str, 'RatingScore'], unscored: int, holding: str):
        self.resolved = resolved
        self.pending = pending
        self.by_rating = by_rating
        self.unscored = unscored
        self.holding = holding

class RatingScore:
    def __init__(self, count: int, hit_rate: Optional[float], mean_alpha: float):
        self.count = count
        self.hit_rate = hit_rate
        self.mean_alpha = mean_alpha

def _alpha(entry: dict) -> Optional[float]:
    # Placeholder for the actual implementation of _alpha
    pass

def _DIRECTION(rating: str) -> int:
    # Placeholder for the actual implementation of _DIRECTION
    pass

RATING_REVIEW = "review"

class TradingMemoryLog:
    def __init__(self, config: dict):
        self.config = config

    def load_entries(self) -> List[dict]:
        # Placeholder for the actual implementation of load_entries
        pass

def summarize(source: Union['BacktestResult', str, Path]) -> BacktestSummary:
    if isinstance(source, BacktestResult):
        path = source.log_path
    elif Path(source).is_file():
        path = Path(source)
    else:
        raise FileNotFoundError(f"no memory log at {source}")

    entries = TradingMemoryLog({"memory_log_path": str(path)}).load_entries()
    resolved_entries = [(e, _alpha(e)) for e in entries if not e["pending"] and e["rating"] != RATING_REVIEW]
    resolved_entries = [(e, a) for e, a in resolved_entries if a is not None]

    by_rating = {}
    for rating in dict.fromkeys(e["rating"] for e, _ in resolved_entries):
        alphas = [a for e, a in resolved_entries if e["rating"] == rating]
        direction = _DIRECTION(rating)
        by_rating[rating] = RatingScore(
            count=len(alphas),
            hit_rate=(sum(a * direction > 0 for a in alphas) / len(alphas)) if direction else None,
            mean_alpha=sum(alphas) / len(alphas),
        )

    unscored_count = sum(1 for e in entries if e["rating"] == RATING_REVIEW)
    windows = {f"{e['holding'][:-1]} trading days" for e, _ in resolved_entries if e.get("holding", "").endswith("d")}

    return BacktestSummary(
        resolved=len(resolved_entries),
        pending=len(entries) - len(resolved_entries) - unscored_count,
        by_rating=by_rating,
        unscored=unscored_count,
        holding=", ".join(sorted(windows)) or "the configured window"
    )
