from datetime import datetime, timedelta

DEFAULT_LOOKBACK_DAYS = 365
MAX_ROWS = 10

def get_macro_data(
    indicator: str,
    as_of_date: str,
    look_back_days: int | None = None,
) -> str:
    """
    Fetch a FRED macroeconomic series as a formatted markdown report.

    Args:
        indicator: A friendly alias or a raw FRED series ID.
        as_of_date: The as-of date (yyyy-mm-dd).
        look_back_days: Trailing window length; None uses DEFAULT_LOOKBACK_DAYS.

    Returns:
        A markdown report with the series title, units, frequency, the latest
        value, the change over the window, and a recent observation table.
    """

    if look_back_days is None:
        look_back_days = DEFAULT_LOOKBACK_DAYS

    end_dt = datetime.strptime(as_of_date, "%Y-%m-%d")
    start_date = (end_dt - timedelta(days=look_back_days)).strftime("%Y-%m-%d")

    meta = _request("series", {"series_id": _resolve_series_id(indicator)}).get("seriess") or []
    if not meta:
        return (
            f"FRED series '{_resolve_series_id(indicator)}' not found. Pass a known alias "
            f"(e.g. 'cpi', 'unemployment') or a valid FRED series ID."
        )

    title = meta[0].get("title", _resolve_series_id(indicator))
    units = meta[0].get("units_short") or meta[0].get("units", "")
    frequency = meta[0].get("frequency", "")
    seasonal = meta[0].get("seasonal_adjustment_short", "")

    observations = _request(
        "series/observations",
        {
            "series_id": _resolve_series_id(indicator),
            "observation_start": start_date,
            "observation_end": as_of_date,
            "sort_order": "asc",
        },
    ).get("observations", [])

    points = [
        (o["date"], o["value"])
        for o in observations
        if o.get("value") not in (".", None, "")
    ]

    header = (
        f"## FRED: {title} ({_resolve_series_id(indicator)})\n"
        f"- Units: {units}\n"
        f"- Frequency: {frequency}"
        f"{f' ({seasonal})' if seasonal else ''}\n"
        f"- Window: {start_date} to {as_of_date}\n"
    )

    if not points:
        return header + (
            f"\nNo observations for {_resolve_series_id(indicator)} in this window. The series may report less frequently than the window "
            f"(try a longer look_back_days), or have no vintage published by then (unpublished as of {min(as_of_date, _fred_today())}, or before ALFRED coverage begins)."
        )

    first_date, first_val = points[0]
    last_date, last_val = points[-1]
    try:
        delta = float(last_val) - float(first_val)
        base = float(first_val)
        pct = f" ({delta / base * 100:+.2f}%)" if base != 0 else ""
        summary = (
            f"\n**Latest:** {last_val} ({last_date}) | "
            f"**Change from {first_date} to {last_date}:** {delta:+.2f}{pct}, "
            f"from {first_val}\n"
        )
    except ValueError:
        summary = f"\n**Latest:** {last_val} ({last_date})\n"

    shown = points
    note = ""
    if len(points) > MAX_ROWS:
        shown = points[-MAX_ROWS:]
        note = f"\n_(showing the most recent {MAX_ROWS} of {len(points)} observations)_\n"

    table = (
        "\n| Date | Value |\n| --- | --- |\n"
        + "\n".join(f"| {d} | {v} |" for d, v in shown)
        + "\n"
    )

    return header + summary + note + table
