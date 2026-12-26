def summarize(source: BacktestResult | str | Path) -> BacktestSummary:
    """Score the settled decisions of a backtest, or of a memory log at a path, by rating."""

    def load_entries(path: Path) -> list[dict]:
        return TradingMemoryLog({"memory_log_path": str(path)}).load_entries()

    def get_rating_score(entries: list[dict]) -> dict[str, RatingScore]:
        resolved = [(e, _alpha(e)) for e in entries
                    if not e["pending"] and e["rating"] != RATING_REVIEW]
        resolved = [(e, a) for e, a in resolved if a is not None]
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

    if isinstance(source, BacktestResult):
        path = source.log_path
    elif Path(source).is_file():
        path = Path(source)
    else:
        raise FileNotFoundError(f"no memory log at {source}")

    entries = load_entries(path)
    by_rating = get_rating_score(entries)
    unscored = sum(1 for e in entries if e["rating"] == RATING_REVIEW)
    windows = {f"{e['holding'][:-1]} trading days" for e, _ in entries
               if (e.get("holding") or "").endswith("d")}

    return BacktestSummary(resolved=len(entries) - unscored,
                           pending=unscored,
                           by_rating=by_rating,
                           unscored=unscored,
                           holding=", ".join(sorted(windows)) or "the configured window")
