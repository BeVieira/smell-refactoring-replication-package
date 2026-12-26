def summarize(source: Union[BacktestResult, str, Path]) -> BacktestSummary:
    if isinstance(source, BacktestResult):
        path = source.log_path
    elif Path(source).is_file():
        path = Path(source)
    else:
        raise FileNotFoundError(f"no memory log at {source}")

    entries = TradingMemoryLog({"memory_log_path": str(path)}).load_entries()

    resolved, unscored = [], 0
    by_rating = {}

    for entry in entries:
        if not entry["pending"] and entry["rating"] != RATING_REVIEW:
            resolved.append((entry, _alpha(entry)))
            direction = _DIRECTION.get(entry["rating"], 0)
            if direction:
                hit_rate = (sum(a * direction > 0 for a in [_alpha(e) for e in resolved if e["rating"] == entry["rating"]]) / len(resolved))
                by_rating[entry["rating"]] = RatingScore(
                    count=len([_alpha(e) for e in resolved if e["rating"] == entry["rating"]]),
                    hit_rate=hit_rate,
                    mean_alpha=sum([_alpha(e) for e in resolved if e["rating"] == entry["rating"]]) / len(resolved)
                )
            else:
                by_rating[entry["rating"]] = RatingScore(count=1, mean_alpha=_alpha(entry))
        elif entry["rating"] == RATING_REVIEW:
            unscored += 1

    windows = {f"{e['holding'][:-1]} trading days" for e in resolved if (e.get("holding") or "").endswith("d")}
    return BacktestSummary(resolved=len(resolved),
                           pending=len(entries) - len(resolved) - unscored,
                           by_rating=by_rating, unscored=unscored,
                           holding=", ".join(sorted(windows)) or "the configured window")
