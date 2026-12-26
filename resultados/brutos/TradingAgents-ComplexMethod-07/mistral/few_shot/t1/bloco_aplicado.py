def summarize(source: BacktestResult | str | Path) -> BacktestSummary:
    def _load_entries(path: Path) -> list[tuple[dict, float | None]]:
        entries = TradingMemoryLog({"memory_log_path": str(path)}).load_entries()
        return [(e, _alpha(e)) for e in entries
                if not e["pending"] and e["rating"] != RATING_REVIEW]

    def _get_by_rating(resolved: list[tuple[dict, float | None]]) -> dict[str, RatingScore]:
        by_rating: dict[str, RatingScore] = {}
        for rating in dict.fromkeys(e["rating"] for e, _ in resolved):
            alphas = [a for e, a in resolved if e["rating"] == rating]
            direction = _DIRECTION.get(rating, 0)
            by_rating[rating] = RatingScore(
                count=len(alphas),
                hit_rate=(sum(a * direction > 0 for a in alphas) / len(alphas)) if direction else None,
                mean_alpha=sum(alphas) / len(alphas),
            )
        return by_rating

    if isinstance(source, BacktestResult):
        path = source.log_path
    elif Path(source).is_file():
        path = Path(source)
    else:
        raise FileNotFoundError(f"no memory log at {source}")

    resolved = _load_entries(path)
    by_rating = _get_by_rating(resolved)
    unscored = sum(1 for e in entries if e["rating"] == RATING_REVIEW)
    windows = {f"{e['holding'][:-1]} trading days" for e, _ in resolved
               if (e.get("holding") or "").endswith("d")}
    return BacktestSummary(resolved=len(resolved),
                           pending=len(entries) - len(resolved) - unscored,
                           by_rating=by_rating, unscored=unscored,
                           holding=", ".join(sorted(windows)) or "the configured window")
