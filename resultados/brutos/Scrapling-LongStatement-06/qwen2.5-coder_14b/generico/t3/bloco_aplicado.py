from typing import Generator, Tuple

def _CookieParser(cookie_string: str) -> Generator[Tuple[str, str], None, None]:
    """Split a cookie string like `a=1; b=2` into (name, value) pairs, keeping each value as it was sent.

    `http.cookies.SimpleCookie` isn't used here because it stops at the first value it considers invalid (a space,
    a double quote, etc.) and silently drops that cookie and every one after it, while browsers send such values.
    """
    _COOKIE_ATTRIBUTES = {"path", "domain", "expires", "secure", "httponly", "samesite"}

    def is_valid_cookie_name(name: str) -> bool:
        return name and name.lower() not in _COOKIE_ATTRIBUTES

    for pair in cookie_string.split(";"):
        name, separator, value = _split_cookie_pair(pair)
        if not separator or not is_valid_cookie_name(name):
            continue
        yield name, value.strip()

def _split_cookie_pair(pair: str) -> Tuple[str, str, str]:
    name, _, value = pair.partition("=")
    return name.strip(), _, value
