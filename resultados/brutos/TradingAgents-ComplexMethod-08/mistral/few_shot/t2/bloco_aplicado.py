def _normalize_crypto(base: str) -> str or None:
    return base if base in _CRYPTO_BASES else None

def _get_canonical_symbol(raw: str) -> str:
    if not isinstance(raw, str) or not raw.strip():
        return raw

    s = raw.strip().upper().rstrip("+")

    if symbol := _normalize_crypto(s):
        return symbol
    elif s in _ALIASES:
        return _ALIASES[s]
    elif len(s) == 6 and s[:3] in _FOREX_CURRENCIES and s[3:] in _FOREX_CURRENCIES:
        return f"{s}=X"
    elif hk := _HK_CODE.match(s):
        return f"{int(hk.group(1)):04d}.HK"
    elif sh := _SHANGHAI_SH.match(s):
        return f"{sh.group(1)}.SS"
    else:
        return s

    canonical = _get_canonical_symbol(s)

    if canonical != raw.strip().upper():
        logger.info("Resolved symbol %r to Yahoo symbol %r", raw, canonical)
    return canonical

def normalize_symbol(raw: str) -> str:
    return _get_canonical_symbol(raw)
