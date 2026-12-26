import re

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

    if s in _ALIASES:
        return _ALIASES[s]
    if crypto := _normalize_crypto(s):
        return crypto
    if _is_forex_pair(s):
        return f"{s}=X"
    if hk := _HK_CODE.match(s):
        return f"{int(hk.group(1)):04d}.HK"
    if sh := _SHANGHAI_SH.match(s):
        return f"{sh.group(1)}.SS"
    
    return s

def _normalize_crypto(symbol: str) -> str:
    # Placeholder for crypto normalization logic
    # This should be implemented based on the actual crypto base and quote rules
    return None

def _is_forex_pair(symbol: str) -> bool:
    return len(symbol) == 6 and symbol[:3] in _FOREX_CURRENCIES and symbol[3:] in _FOREX_CURRENCIES

# Example regex patterns for HK and Shanghai rules
_HK_CODE = re.compile(r'^(\d+)\.HK$')
_SHANGHAI_SH = re.compile(r'^(\d+)\.SH$')

# Example aliases dictionary
_ALIASES = {
    # Example aliases
    'GC=F': 'GC=F',
    '^GSPC': '^GSPC'
}

# Example forex currencies set
_FOREX_CURRENCIES = {
    # Example forex currencies
    'USD', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'CHF', 'NZD', 'SEK', 'NOK', 'DKK', 'HUF', 'PLN', 'RON', 'BGN', 'TRY', 'ILS', 'ZAR', 'MXN', 'CLP', 'COP', 'PEN', 'ARS', 'VES', 'CRC', 'UYU', 'PYG', 'BOB', 'GTQ', 'PAB', 'SVC', 'HNL', 'NIO', 'CRC', 'DOP', 'ETB', 'MGA', 'MWK', 'MZN', 'NAD', 'NGN', 'RWF', 'ZMW', 'ZWL'
}
