def normalize_symbol(raw: str) -> str:
    """Map a user/broker symbol to its canonical Yahoo Finance symbol."""
    if not isinstance(raw, str) or not raw.strip():
        return raw

    s = raw.strip().upper()
    s = s.rstrip("+")

    if s in _ALIASES:
        return _ALIASES[s]

    crypto = _normalize_crypto(s)
    if crypto is not None:
        return crypto

    if len(s) == 6 and s[:3] in _FOREX_CURRENCIES and s[3:] in _FOREX_CURRENCIES:
        return f"{s}=X"

    if hk := _HK_CODE.match(s):
        return f"{int(hk.group(1)):04d}.HK"

    if sh := _SHANGHAI_SH.match(s):
        return f"{sh.group(1)}.SS"

    return s
