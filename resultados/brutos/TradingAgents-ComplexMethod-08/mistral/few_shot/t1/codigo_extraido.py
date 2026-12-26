def _normalize_crypto(symbol: str) -> str or None:
    base, quote = symbol.split('/')
    if base in _CRYPTO_BASES:
        return f"{base}-{quote}"
    return None

def _normalize_symbol(raw: str) -> str:
    if not isinstance(raw, str) or not raw.strip():
        return raw

    s = raw.strip().upper().rstrip("+")

    if symbol := _normalize_crypto(s):
        return symbol
    elif s in _ALIASES:
        canonical = _ALIASES[s]
    elif len(s) == 6 and s[:3] in _FOREX_CURRENCIES and s[3:] in _FOREX_CURRENCIES:
        canonical = f"{s}=X"
    elif hk := _HK_CODE.match(s):
        canonical = f"{int(hk.group(1)):04d}.HK"
    elif sh := _SHANGHAI_SH.match(s):
        canonical = f"{sh.group(1)}.SS"
    else:
        canonical = s

    if canonical != raw.strip().upper():
        logger.info("Resolved symbol %r to Yahoo symbol %r", raw, canonical)
    return canonical

def normalize_symbol(raw: str) -> str:
    return _normalize_symbol(raw)
