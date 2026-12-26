def _get_canonical_symbol(raw):
    if not isinstance(raw, str) or not raw.strip():
        return raw

    s = raw.strip().upper().rstrip("+")

    def _normalize_crypto():
        base, quote = s.split("-") if s.split("-") else (None, None)
        return f"{base}-USD" if base in _CRYPTO_BASES else None

    crypto = _normalize_crypto()
    canonical = _get_canonical(s, crypto)

    def _log_if_changed(raw, canonical):
        if canonical != raw.strip().upper():
            logger.info("Resolved symbol %r to Yahoo symbol %r", raw, canonical)

    _log_if_changed(raw, canonical)
    return canonical

def _get_canonical(s, crypto):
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

def normalize_symbol(raw):
    return _get_canonical_symbol(raw)
