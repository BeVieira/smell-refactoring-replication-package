def _CookieParser(cookie_string: str) -> Generator[Tuple[str, str], None, None]:
    """Split a cookie string like `a=1; b=2` into (name, value) pairs, keeping each value as it was sent.

    `http.cookies.SimpleCookie` isn't used here because it stops at the first value it considers invalid (a space,
    a double quote, etc.) and silently drops that cookie and every one after it, while browsers send such values.
    """
    for pair in cookie_string.split(";"):
        name, separator, value = _parse_pair(pair)
        if not _is_valid_cookie(name, separator):
            continue
        yield name, value.strip()

def _parse_pair(pair: str) -> Tuple[str, str, str]:
    return pair.partition("=")

def _is_valid_cookie(name: str, separator: str) -> bool:
    return separator and name and name.lower() not in _COOKIE_ATTRIBUTES
