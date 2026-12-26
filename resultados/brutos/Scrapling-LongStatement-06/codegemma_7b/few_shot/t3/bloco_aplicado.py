def _CookieParser(cookie_string: str) -> Generator[Tuple[str, str], None, None]:
    """Split a cookie string like `a=1; b=2` into (name, value) pairs, keeping each value as it was sent.

    `http.cookies.SimpleCookie` isn't used here because it stops at the first value it considers invalid (a space,
    a double quote, etc.) and silently drops that cookie and every one after it, while browsers send such values.
    """
    pairs = [pair.strip() for pair in cookie_string.split(";")]
    for pair in pairs:
        try:
            name, _, value = pair.partition("=")
            if name and name.lower() not in _COOKIE_ATTRIBUTES:
                yield name.strip(), value.strip()
        except ValueError:
            pass
