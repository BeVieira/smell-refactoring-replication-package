from functools import cache
from re import sub
from typing import Optional

ALIASES = {
    'bank_of_japan_rate': 'TBILR019NWDB',
    # Add more aliases as needed
}

MAX_FRED_ID_LENGTH = 30

@cache
def _is_valid_candidate(candidate: str) -> bool:
    return bool(candidate) and len(candidate) <= MAX_FRED_ID_LENGTH and not any(c.isspace() for c in candidate)

def _resolve_series_id(indicator: str) -> str:
    indicator = indicator.strip().lower()
    if indicator in ALIASES:
        return ALIASES[indicator]
    candidate = sub(r'\s+', '_', indicator).upper()
    if not _is_valid_candidate(candidate):
        raise ValueError(
            f"'{indicator}' is not a known macro alias or a valid FRED series ID. "
            f"Use an alias (e.g. 'cpi', 'unemployment', '10y_treasury') or a raw "
            f"FRED series ID (e.g. 'CPIAUCSL') with a length of {MAX_FRED_ID_LENGTH} or less."
        )
    return candidate
