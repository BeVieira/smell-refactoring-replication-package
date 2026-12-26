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

def _get_normalized_crypto_or_currency(symbol: str) -> str or None:
        return f"{symbol.replace('-', '')}-USD" if any(crypto in symbol for crypto in _FOREX_CURRENCIES) else None

def _is_forex_pair(symbol: str) -> bool:
    return len(symbol) == 6 and symbol[:3] in _FOREX_CURRENCIES and symbol[3:] in _FOREX_CURRENCIES

def _get_normalized_forex_pair(symbol: str) -> str:
    return f"{symbol}=X" if _is_forex_pair(symbol) else None

def _get_normalized_hk_code(symbol: str) -> str:
    match = _HK_CODE_PATTERN.match(symbol)
    return f"{int(match.group(1)):04d}.HK" if match else None

def _get_normalized_shanghai_sh(symbol: str) -> str:
    match = _SHANGHAI_SH_PATTERN.match(symbol)
    return f"{match.group(1)}.SS" if match else None

def normalize_symbol(raw: str) -> str:
    if not isinstance(raw, str) or not raw.strip():
        return raw

    s = raw.strip().upper().rstrip("+")

    crypto = _get_normalized_crypto_or_currency(s)
    canonical = s if not crypto else crypto
    if s in _ALIASES:
        canonical = _ALIASES[s]
    elif _is_forex_pair(s):
        canonical = _get_normalized_forex_pair(s)
    elif hk := _get_normalized_hk_code(s):
        canonical = hk
    elif sh := _get_normalized_shanghai_sh(s):
        canonical = sh

    if canonical != raw.strip().upper():
        logger.info("Resolved symbol %r to Yahoo symbol %r", raw, canonical)
    return canonical
