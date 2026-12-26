def get_macro_data(indicator, as_of_date, look_back_days=None):
    def _get_look_back_days():
        return look_back_days if look_back_days is not None else DEFAULT_LOOKBACK_DAYS

    def _pin_data_vintage(as_of_date):
        return min(as_of_date, _fred_today())

    def _resolve_series_id(indicator):
        try:
            return indicator
        except ValueError as e:
            return f"FRED: {e}"

    def _get_meta(series_id):
        return _request("series", {"series_id": series_id, "realtime_start": _pin_data_vintage(as_of_date), "realtime_end": _pin_data_vintage(as_of_date)}).get("seriess") or []

    def _get_info(meta):
        info = meta[0]
        title = info.get("title", series_id)
        units = info.get("units_short") or info.get("units", "")
        frequency = info.get("frequency", "")
        seasonal = info.get("seasonal_adjustment_short", "")
        return title, units, frequency, seasonal

    def _get_observations(series_id, start_date, as_of_date):
        return _request(
            "series/observations",
            {
                "series_id": series_id,
                "observation_start": start_date,
                "observation_end": as_of_date,
                "sort_order": "asc",
                "realtime_start": _pin_data_vintage(as_of_date),
                "realtime_end": _pin_data_vintage(as_of_date),
            },
        ).get("observations", [])

    def _filter_observations(observations):
        return [
            (o["date"], o["value"])
            for o in observations
            if o.get("value") not in (".", None, "")
        ]

    def _format_header(title, units, frequency, seasonal):
        pit = _pin_data_vintage(as_of_date)
        return (
            f"## FRED: {title} ({series_id})\n"
            f"- Units: {units}\n"
            f"- Frequency: {frequency}"
            f"{f' ({seasonal})' if seasonal else ''}\n"
            f"- Window: {start_date} to {as_of_date}\n"
        )

    def _format_summary(points):
        first_date, first_val = points[0]
        last_date, last_val = points[-1]
        try:
            delta = float(last_val) - float(first_val)
            base = float(first_val)
            pct = f" ({delta / base * 100:+.2f}%)" if base != 0 else ""
            return (
                f"\n**Latest:** {last_val} ({last_date}) | "
                f"**Change from {first_date} to {last_date}:** {delta:+.2f}{pct}, "
                f"from {first_val}\n"
            )
        except ValueError:
            return f"\n**Latest:** {last_val} ({last_date})\n"

    def _format_table(points):
        shown = points
        note = ""
        if len(points) > MAX_ROWS:
            shown = points[-MAX_ROWS:]
            note = f"\n_(showing the most recent {MAX_ROWS} of {len(points)} observations)_\n"

        return (
            "\n| Date | Value |\n| --- | --- |\n"
            + "\n".join(f"| {d} | {v} |" for d, v in shown)
            + "\n"
            + note
        )

    look_back_days = _get_look_back_days()
    end_dt = datetime.strptime(as_of_date, "%Y-%m-%d")
    start_date = (end_dt - timedelta(days=look_back_days)).strftime("%Y-%m-%d")
    series_id = _resolve_series_id(indicator)
    meta = _get_meta(series_id)
    if not meta:
        return (
            f"FRED series '{series_id}' not found. Pass a known alias "
            f"(e.g. 'cpi', 'unemployment') or a valid FRED series ID."
        )
    title, units, frequency, seasonal = _get_info(meta)
    observations = _get_observations(series_id, start_date, as_of_date)
    points = _filter_observations(observations)
    header = _format_header(title, units, frequency, seasonal)
    summary = _format_summary(points)
    table = _format_table(points)
    return header + summary + table
