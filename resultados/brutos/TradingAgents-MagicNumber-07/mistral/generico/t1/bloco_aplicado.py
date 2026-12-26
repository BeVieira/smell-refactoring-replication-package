from functools import cache
from re import sub

ALIASES = {
    'bank_of_japan_rate': 'TBILR019NWDB',
    # Add more aliases as needed
}

@cache
def validate_fred_id(candidate):
    return not (not candidate or len(candidate) > 30 or any(c.isspace() for c in candidate))

def _resolve_series_id(indicator):
    indicator = indicator.strip().lower()
    if indicator in ALIASES:
        return ALIASES[indicator]
    candidate = sub(r'\s+', '_', indicator).upper()
    if not validate_fred_id(candidate):
        raise ValueError(
            f"'{indicator}' is not a known macro alias or a valid FRED series ID. "
            f"Use an alias (e.g. 'cpi', 'unemployment', '10y_treasury') or a raw "
            f"FRED series ID (e.g. 'CPIAUCSL')."
        )
    return candidate
