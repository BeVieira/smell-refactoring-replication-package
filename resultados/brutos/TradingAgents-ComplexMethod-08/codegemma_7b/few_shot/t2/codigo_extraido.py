def normalize_symbol(raw: str) -> str:
    """Map a user/broker symbol to its canonical Yahoo Finance symbol."""

    def _normalize_crypto(s):
        if "-" in s or s.endswith(("USD", "USDT", "USDC")):
            return f"{s.split('-')[0]}-USD"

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
    elif hk := _HK_CODE.match(s):
        return f"{int(hk.group(1)):04d}.HK"
    elif sh := _SHANGHAI_SH.match(s):
        return f"{sh.group(1)}.SS"
    else:
        return s
