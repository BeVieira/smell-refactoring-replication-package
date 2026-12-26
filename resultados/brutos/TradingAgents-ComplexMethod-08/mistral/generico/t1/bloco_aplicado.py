from re import compile as re_compile
from typing import Dict

_ALIASES = {
    "XAUUSD+": "XAUUSD",
    # ... (add other aliases here)
}

_FOREX_CURRENCIES = {
    "USD",
    "USDT",
    "USDC",
    # ... (add other currencies here)
}

_HK_CODE_PATTERN = re_compile(r"^(\d{4})\.HK$")
_SHANGHAI_SH_PATTERN = re_compile(r"^(6\d{5})\.SH$")

def _normalize_crypto(symbol: str) -> str or None:
    if any(crypto in symbol for crypto in _FOREX_CURRENCIES):
        return f"{symbol.replace('-', '')}-USD"
    return None

def normalize_symbol(raw: str) -> str:
    if not isinstance(raw, str) or not raw.strip():
        return raw

    s = raw.strip().upper().rstrip("+")

    crypto = _normalize_crypto(s)
    if s in _ALIASES:
        canonical = _ALIASES[s]
    elif crypto is not None:
        canonical = crypto
    elif len(s) == 6 and s[:3] in _FOREX_CURRENCIES and s[3:] in _FOREX_CURRENCIES:
        canonical = f"{s}=X"
    elif hk := _HK_CODE_PATTERN.match(s):
        canonical = f"{int(hk.group(1)):04d}.HK"
    elif sh := _SHANGHAI_SH_PATTERN.match(s):
        canonical = f"{sh.group(1)}.SS"
    else:
        canonical = s

    if canonical != raw.strip().upper():
        logger.info("Resolved symbol %r to Yahoo symbol %r", raw, canonical)
    return canonical
