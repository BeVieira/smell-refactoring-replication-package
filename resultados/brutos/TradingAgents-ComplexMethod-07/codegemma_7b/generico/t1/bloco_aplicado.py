from pathlib import Path

class BacktestSummary:
    def __init__(self, resolved, pending, by_rating, unscored, holding):
        self.resolved = resolved
        self.pending = pending
        self.by_rating = by_rating
        self.unscored = unscored
        self.holding = holding

def summarize(source: BacktestResult | str | Path) -> BacktestSummary:
    """Score the settled decisions of a backtest, or of a memory log at a path, by rating."""
    path = get_path(source)
    entries = TradingMemoryLog({"memory_log_path": str(path)}).load_entries()
    resolved = [(e, _alpha(e)) for e in entries if not e["pending"] and e["rating"] != RATING_REVIEW]
    resolved = [(e, a) for e, a in resolved if a is not None]
    by_rating = calculate_by_rating(resolved)
    unscored = sum(1 for e in entries if e["rating"] == RATING_REVIEW)
    windows = get_windows(resolved)
    return BacktestSummary(resolved=len(resolved),
                           pending=len(entries) - len(resolved) - unscored,
                           by_rating=by_rating, unscored=unscored,
                           holding=", ".join(sorted(windows)) or "the configured window")

def get_path(source):
    if isinstance(source, BacktestResult):
        return source.log_path
    elif Path(source).is_file():
        return Path(source)
    else:
        raise FileNotFoundError(f"no memory log at {source}")

def calculate_by_rating(resolved):
    by_rating = {}
    for rating in dict.fromkeys(e["rating"] for e, _ in resolved):
        alphas = [a for e, a in resolved if e["rating"] == rating]
        direction = _DIRECTION.get(rating, 0)
        by_rating[rating] = RatingScore(
            count=len(alphas),
            hit_rate=(sum(a * direction > 0 for a in alphas) / len(alphas)) if direction else None,
            mean_alpha=sum(alphas) / len(alphas),
        )
    return by_rating

def get_windows(resolved):
    return {f"{e['holding'][:-1]} trading days" for e, _ in resolved if (e.get("holding") or "").endswith("d")}
