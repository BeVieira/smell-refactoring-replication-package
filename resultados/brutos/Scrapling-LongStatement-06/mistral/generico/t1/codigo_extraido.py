_COOKIE_ATTRIBUTES = {"expires", "max-age", "domain", "path", "secure", "httponly"}

def _is_valid_name(name: str) -> bool:
    return not name or name.lower() in _COOKIE_ATTRIBUTES

def _CookieParser(cookie_string: str) -> Generator[Tuple[str, str], None, None]:
    def _parse_pair(pair: str) -> Tuple[str, str]:
        name, separator, value = pair.partition("=")
        name = name.strip()
        value = value.strip()
        return name, value

    for pair in cookie_string.split(";"):
        name, value = _parse_pair(pair)
        if not separator or not name or _is_valid_name(name):
            continue
        yield name, value

