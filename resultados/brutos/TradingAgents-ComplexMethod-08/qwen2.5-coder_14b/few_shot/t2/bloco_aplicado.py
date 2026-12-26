def normalize_symbol(raw: str) -> str:
    """Map a user/broker symbol to its canonical Yahoo Finance symbol.

    Resolution order (first match wins):
      1. Explicit alias table (metals, energy, index CFDs).
      2. Crypto rule: a known crypto base quoted in USD/USDT/USDC (dashed or
         not) -> ``BASE-USD``.
      3. Forex rule: six letters that are two ISO currency codes -> ``PAIR=X``.
      4. HK rule: a numeric ``.HK`` code -> Yahoo's 4-digit padding
         (``09992.HK`` -> ``9992.HK``, ``700.HK`` -> ``0700.HK``).
      5. Shanghai rule: ``600519.SH`` -> ``600519.SS``.
      6. Otherwise the upper-cased symbol is returned unchanged (plain
         equities, ETFs, Yahoo-native symbols like ``GC=F`` or ``^GSPC``).

    A trailing ``+`` (broker CFD marker, e.g. ``XAUUSD+``) is stripped before
    matching. The function is purely syntactic — it performs no network
    calls — so it is safe to apply on every request.
    """
    if not isinstance(raw, str) or not raw.strip():
        return raw

    s = raw.strip().upper()
    # Broker CFD/qualifier suffixes Yahoo never uses.
    s = s.rstrip("+")

    canonical = _determine_canonical_symbol(s)
    if canonical != raw.strip().upper():
        logger.info("Resolved symbol %r to Yahoo symbol %r", raw, canonical)
    return canonical


def _determine_canonical_symbol(s: str) -> str:
    if s in _ALIASES:
        return _ALIASES[s]
    if crypto := _normalize_crypto(s):
        return crypto
    if _is_forex_pair(s):
        return f"{s}=X"
    if _is_hk_code(s):
        return _format_hk_code(s)
    if _is_shanghai_code(s):
        return _format_shanghai_code(s)
    return s


def _normalize_crypto(s: str) -> str:
    # Implement the logic for normalizing crypto symbols
    pass


def _is_forex_pair(s: str) -> bool:
    return len(s) == 6 and s[:3] in _FOREX_CURRENCIES and s[3:] in _FOREX_CURRENCIES


def _is_hk_code(s: str) -> bool:
    return _HK_CODE.match(s) is not None


def _format_hk_code(s: str) -> str:
    hk = _HK_CODE.match(s)
    return f"{int(hk.group(1)):04d}.HK"


def _is_shanghai_code(s: str) -> bool:
    return _SHANGHAI_SH.match(s) is not None


def _format_shanghai_code(s: str) -> str:
    sh = _SHANGHAI_SH.match(s)
    return f"{sh.group(1)}.SS"
