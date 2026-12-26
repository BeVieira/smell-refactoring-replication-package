def summarize(source: BacktestResult | str | Path) -> BacktestSummary:
    """Score the settled decisions of a backtest, or of a memory log at a path, by rating."""
    path = get_path(source)
    entries = load_entries(path)
    resolved = filter_resolved_entries(entries)
    by_rating = calculate_rating_scores(resolved)
    unscored = count_unscored_entries(entries)
    windows = get_windows(resolved)
    return BacktestSummary(
        resolved=len(resolved),
        pending=len(entries) - len(resolved) - unscored,
        by_rating=by_rating,
        unscored=unscored,
        holding=", ".join(sorted(windows)) or "the configured window"
    )

def get_path(source: BacktestResult | str | Path) -> Path:
    if isinstance(source, BacktestResult):
        path = source.log_path
    elif Path(source).is_file():
        path = Path(source)
    else:
        raise FileNotFoundError(f"no memory log at {source}")
    return path

def load_entries(path: Path) -> list[dict]:
    return TradingMemoryLog({"memory_log_path": str(path)}).load_entries()

def filter_resolved_entries(entries: list[dict]) -> list[tuple[dict, float]]:
    resolved = [(e, _alpha(e)) for e in entries
                if not e["pending"] and e["rating"] != RATING_REVIEW]
    return [(e, a) for e, a in resolved if a is not None]

def calculate_rating_scores(resolved: list[tuple[dict, float]]) -> dict[str, RatingScore]:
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

def count_unscored_entries(entries: list[dict]) -> int:
    return sum(1 for e in entries if e["rating"] == RATING_REVIEW)

def get_windows(resolved: list[tuple[dict, float]]) -> set[str]:
    return {f"{e['holding'][:-1]} trading days" for e, _ in resolved
            if (e.get("holding") or "").endswith("d")}
