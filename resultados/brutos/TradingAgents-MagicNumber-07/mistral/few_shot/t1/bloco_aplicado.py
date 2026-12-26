MAX_ALLOWED_LENGTH = 30
ALLOWED_CHARS = set("abcdefghijklmnopqrstuvwxyz0123456789_")

def _is_valid_series_id(indicator: str) -> bool:
    return not (indicator or len(indicator) > MAX_ALLOWED_LENGTH or any(c not in ALLOWED_CHARS for c in indicator))

def _resolve_series_id(indicator: str) -> str:
    key = indicator.strip().lower().replace(" ", "_").replace("-", "_")
    if key in MACRO_SERIES:
        return MACRO_SERIES[key]
    if _is_valid_series_id(indicator):
        return indicator
    raise ValueError(
        f"'{indicator}' is not a known macro alias or a valid FRED series ID. "
        f"Use an alias (e.g. 'cpi', 'unemployment', '10y_treasury') or a raw "
        f"FRED series ID (e.g. 'CPIAUCSL')."
    )
