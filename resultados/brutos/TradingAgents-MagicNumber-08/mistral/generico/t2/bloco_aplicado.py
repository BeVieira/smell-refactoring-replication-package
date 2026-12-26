from datetime import timedelta, datetime
from typing import Optional

DEFAULT_LOOKBACK_DAYS = 365
MAX_ROWS = 10
LOOKBACK_DAYS_KEY = 'look_back_days'

def _fred_today() -> str:
    return datetime.now().strftime("%Y-%m-%d")

def _resolve_series_id(indicator: str) -> str:
    # Your custom series resolution logic here
    pass

def get_macro_data(
    indicator: str,
    as_of_date: str,
    look_back_days: Optional[int] = None,
) -> str:
    look_back_days = look_back_days if look_back_days is not None else DEFAULT_LOOKBACK_DAYS
    look_back_days_str = str(look_back_days)

    end_dt = datetime.strptime(as_of_date, "%Y-%m-%d")
    start_date = (end_dt - timedelta(days=look_back_days)).strftime("%Y-%m-%d")

    realtime = {"realtime_start": min(as_of_date, _fred_today()), "realtime_end": min(as_of_date, _fred_today())}
    series_id = _resolve_series_id(indicator)
    meta = _request("series", {"series_id": series_id, **realtime}).get("seriess", [])

    if not meta:
        return f"FRED series '{series_id}' not found. Pass a known alias " \
               f"(e.g. 'cpi', 'unemployment') or a valid FRED series ID."

    info = meta[0]
    title = info.get("title", series_id)
    units = info.get("units_short") or info.get("units", "")
    frequency = info.get("frequency", "")
    seasonal = info.get("seasonal_adjustment_short", "")

    observations = _request(
        "series/observations",
        {
            "series_id": series_id,
            "observation_start": start_date,
            "observation_end": as_of_date,
            "sort_order": "asc",
            **realtime,
        },
    ).get("observations", [])

    points = [
        (o["date"], o["value"])
        for o in observations
        if o.get("value") not in (".", None, "")
    ]

    header = (
        f"## FRED: {title} ({series_id})\n"
        f"- Units: {units}\n"
        f"- Frequency: {frequency}"
        f"{f' ({seasonal})' if seasonal else ''}\n"
        f"- Window: {start_date} to {as_of_date}\n"
    )

    if not points:
        lookback_days_str_formatted = lookback_days_str.replace("_", " ")
        return header + (
            f"\nNo observations for {series_id} in this window at the {realtime['realtime_start']} "
            f"vintage. The series may report less frequently than the window "
            f"(try a longer {LOOKBACK_DAYS_KEY}), or have no vintage published by "
            f"then (unpublished as of {realtime['realtime_start']}, or before ALFRED coverage begins)."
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
