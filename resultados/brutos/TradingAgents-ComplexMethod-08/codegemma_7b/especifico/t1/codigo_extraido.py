def normalize_symbol(raw: str) -> str:
    """Map a user/broker symbol to its canonical Yahoo Finance symbol."""
    if not isinstance(raw, str) or not raw.strip():
        return raw

    s = raw.strip().upper()
    s = s.rstrip("+")

    crypto = _normalize_crypto(s)
    if s in _ALIASES:
        return _ALIASES[s]
    elif crypto is not None:
        return crypto
    elif len(s) == 6 and s[:3] in _FOREX_CURRENCIES and s[3:] in _FOREX_CURRENCIES:
        return f"{s}=X"
    elif _HK_CODE.match(s):
        return f"{int(_HK_CODE.match(s).group(1)):04d}.HK"
    elif _SHANGHAI_SH.match(s):
        return f"{_SHANGHAI_SH.match(s).group(1)}.SS"
    else:
        return s
