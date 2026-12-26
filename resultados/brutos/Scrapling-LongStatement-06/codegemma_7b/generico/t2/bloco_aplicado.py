from typing import Generator, Tuple

_COOKIE_ATTRIBUTES = {"comment", "expires", "max-age", "path", "secure", "httponly"}

def parse_cookie_string(cookie_string: str) -> Generator[Tuple[str, str], None, None]:
    """Split a cookie string like `a=1; b=2` into (name, value) pairs, keeping each value as it was sent.

    `http.cookies.SimpleCookie` isn't used here because it stops at the first value it considers invalid (a space,
    a double quote, etc.) and silently drops that cookie and every one after it, while browsers send such values.
    """
    pairs = cookie_string.split(";")
    for pair in pairs:
        name, separator, value = pair.partition("=")
        name = name.strip()
        if not separator or not name or name.lower() in _COOKIE_ATTRIBUTES:
            continue
        yield name, value.strip()
