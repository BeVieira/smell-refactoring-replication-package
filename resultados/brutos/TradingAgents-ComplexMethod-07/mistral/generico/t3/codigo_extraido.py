def summarize(source: Union[BacktestResult, str, Path]) -> BacktestSummary:
    path = _get_path(source)
    entries = TradingMemoryLog({"memory_log_path": str(path)}).load_entries()

    resolved, unscored = [], 0
    by_rating = {}

    for entry in entries:
        if not entry["pending"] and entry["rating"] != RATING_REVIEW:
            resolved.append((entry, _alpha(entry)))
            direction = _DIRECTION.get(entry["rating"], 0)
            if direction:
                by_rating[entry["rating"]] = _calculate_rating_score(resolved, entry, direction)
            else:
                by_rating[entry["rating"]] = RatingScore(count=1, mean_alpha=_alpha(entry))
        elif entry["rating"] == RATING_REVIEW:
            unscored += 1

    windows = _get_windows(resolved)
    return BacktestSummary(resolved=len(resolved),
                           pending=len(entries) - len(resolved) - unscored,
                           by_rating=by_rating, unscored=unscored,
                           holding=", ".join(sorted(windows)) or "the configured window")

def _get_path(source: Union[BacktestResult, str, Path]) -> Path:
    if isinstance(source, BacktestResult):
        return source.log_path
    elif Path(source).is_file():
        return Path(source)
    else:
        raise FileNotFoundError(f"no memory log at {source}")

def _get_windows(resolved: list[tuple[dict, float]]) -> list[str]:
    return {e['holding'][:-1] for e in resolved if (e.get("holding") or "").endswith("d")}

def _calculate_rating_score(resolved: list[tuple[dict, float]], entry: dict, direction: int) -> RatingScore:
    hit_rate = sum(a * direction > 0 for a in [_alpha(e) for e in resolved if e["rating"] == entry["rating"]]) / len(resolved)
    return RatingScore(
        count=len([_alpha(e) for e in resolved if e["rating"] == entry["rating"]]),
        hit_rate=hit_rate,
        mean_alpha=sum([_alpha(e) for e in resolved if e["rating"] == entry["rating"]]) / len(resolved)
    )
