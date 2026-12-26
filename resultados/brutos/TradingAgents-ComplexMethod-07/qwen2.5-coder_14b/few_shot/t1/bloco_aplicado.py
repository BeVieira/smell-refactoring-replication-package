def summarize(source: BacktestResult | str | Path) -> BacktestSummary:
    """Score the settled decisions of a backtest, or of a memory log at a path, by rating."""
    path = _get_path(source)
    entries = TradingMemoryLog({"memory_log_path": str(path)}).load_entries()
    resolved = _filter_resolved_entries(entries)
    by_rating = _calculate_rating_scores(resolved)
    unscored = _count_unscored_entries(entries)
    windows = _get_windows(resolved)
    return BacktestSummary(
        resolved=len(resolved),
        pending=len(entries) - len(resolved) - unscored,
        by_rating=by_rating,
        unscored=unscored,
        holding=", ".join(sorted(windows)) or "the configured window"
    )

def _get_path(source: BacktestResult | str | Path) -> Path:
    if isinstance(source, BacktestResult):
        path = source.log_path
    elif Path(source).is_file():
        path = Path(source)
    else:
        raise FileNotFoundError(f"no memory log at {source}")
    return path

def _filter_resolved_entries(entries) -> list:
    resolved = [(e, _alpha(e)) for e in entries if not e["pending"] and e["rating"] != RATING_REVIEW]
    return [(e, a) for e, a in resolved if a is not None]

def _calculate_rating_scores(resolved) -> dict[str, RatingScore]:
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

def _count_unscored_entries(entries) -> int:
    return sum(1 for e in entries if e["rating"] == RATING_REVIEW)

def _get_windows(resolved) -> set:
    return {f"{e['holding'][:-1]} trading days" for e, _ in resolved if (e.get("holding") or "").endswith("d")}
