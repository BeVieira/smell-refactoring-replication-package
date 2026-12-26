from typing import List, Dict, Optional

class RatingScore:
    def __init__(self, count: int, hit_rate: Optional[float], mean_alpha: float):
        self.count = count
        self.hit_rate = hit_rate
        self.mean_alpha = mean_alpha

class BacktestSummary:
    def __init__(self, resolved: int, pending: int, by_rating: Dict[str, RatingScore], unscored: int, holding: str):
        self.resolved = resolved
        self.pending = pending
        self.by_rating = by_rating
        self.unscored = unscored
        self.holding = holding

def summarize(source: BacktestResult | str | Path) -> BacktestSummary:
    """Score the settled decisions of a backtest, or of a memory log at a path, by rating."""
    if isinstance(source, BacktestResult):
        path = source.log_path or Path()  # Handle empty log paths
    elif Path(source).is_file():
        path = Path(source)
    else:
        raise FileNotFoundError(f"no memory log at {source}")

    entries = TradingMemoryLog({"memory_log_path": str(path)}).load_entries()
    resolved_entries = [entry for entry in entries if not entry["pending"] and entry["rating"] != RATING_REVIEW]

    def calculate_rating_score(entry):
        rating = entry["rating"]
        alpha = _alpha(entry)

        if rating not in rating_scores:
            direction = _DIRECTION.get(rating, 0)
            rating_scores[rating] = RatingScore(
                count=0,
                hit_rate=None,
                mean_alpha=0,
            )

        rating_scores[rating].count += 1
        rating_scores[rating].mean_alpha += alpha

        if alpha is not None and direction is not None:
            if alpha * direction > 0:
                rating_scores[rating].hit_rate = (rating_scores[rating].hit_rate or 0) + 1 / rating_scores[rating].count

    [calculate_rating_score(entry) for entry in resolved_entries]

    unscored_entries = [entry for entry in entries if entry["rating"] == RATING_REVIEW]
    holding_windows = {entry["holding"][:-1] for entry in resolved_entries if entry.get("holding")}

    return BacktestSummary(
        resolved=len(resolved_entries),
        pending=len(entries) - len(resolved_entries) - len(unscored_entries),
        by_rating={rating: score for rating, score in rating_scores.items()},
        unscored=len(unscored_entries),
        holding=", ".join(sorted(holding_windows)) or "the configured window",
    )
