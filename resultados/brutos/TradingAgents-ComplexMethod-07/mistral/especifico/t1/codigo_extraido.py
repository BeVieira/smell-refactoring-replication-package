def _get_path(source):
    if isinstance(source, BacktestResult):
        return source.log_path
    elif Path(source).is_file():
        return Path(source)
    else:
        raise FileNotFoundError(f"no memory log at {source}")

def _filtered_entries(entries):
    return [(e, _alpha(e)) for e in entries
            if not e["pending"] and e["rating"] != RATING_REVIEW]

def _filtered_and_rated_entries(filtered_entries):
    return [(e, a) for e, a in filtered_entries if a is not None]

def _rating_scores(filtered_and_rated_entries):
    by_rating = {}
    for rating in dict.fromkeys(e["rating"] for e, _ in filtered_and_rated_entries):
        alphas = [a for e, a in filtered_and_rated_entries if e["rating"] == rating]
        direction = _DIRECTION.get(rating, 0)
        by_rating[rating] = RatingScore(
            count=len(alphas),
            hit_rate=(sum(a * direction > 0 for a in alphas) / len(alphas)) if direction else None,
            mean_alpha=sum(alphas) / len(alphas),
        )
    return by_rating

def summarize(source):
    path = _get_path(source)
    entries = TradingMemoryLog({"memory_log_path": str(path)}).load_entries()
    resolved = _filtered_entries(entries)
    resolved = _filtered_and_rated_entries(resolved)
    unscored = sum(1 for e in entries if e["rating"] == RATING_REVIEW)
    windows = {f"{e['holding'][:-1]} trading days" for e, _ in resolved
               if (e.get("holding") or "").endswith("d")}
    return BacktestSummary(resolved=len(resolved),
                           pending=len(entries) - len(resolved) - unscored,
                           by_rating=_rating_scores(resolved), unscored=unscored,
                           holding=", ".join(sorted(windows)) or "the configured window")
