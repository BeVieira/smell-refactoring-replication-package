def _get_canonical_symbol(raw):
    if not isinstance(raw, str) or not raw.strip():
        return raw

    s = raw.strip().upper().rstrip("+")

    def _normalize_crypto(symbol):
        base, quote = symbol.split("-")
        if base in _CRYPTO_BASES:
            return f"{base}-USD"

    crypto = _normalize_crypto(s)
    if s in _ALIASES:
        canonical = _ALIASES[s]
    elif crypto is not None:
        canonical = crypto
    elif len(s) == 6 and s[:3] in _FOREX_CURRENCIES and s[3:] in _FOREX_CURRENCIES:
        canonical = f"{s}=X"
    elif hk := _HK_CODE.match(s):
        canonical = f"{int(hk.group(1)):04d}.HK"
    elif sh := _SHANGHAI_SH.match(s):
        canonical = f"{sh.group(1)}.SS"
    else:
        canonical = s

    def _log_if_changed(raw, canonical):
        if canonical != raw.strip().upper():
            logger.info("Resolved symbol %r to Yahoo symbol %r", raw, canonical)

    _log_if_changed(raw, canonical)
    return canonical

def normalize_symbol(raw):
    return _get_canonical_symbol(raw)
