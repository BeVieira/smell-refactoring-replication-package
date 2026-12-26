def _CookieParser(cookie_string: str) -> Generator[Tuple[str, str], None, None]:
    def _parse_pair(pair: str) -> (str, str) or None:
        name, separator, value = pair.partition("=")
        if not separator or not name:
            return None
        return name.strip(), value.strip()

    _COOKIE_ATTRIBUTES = set()

    for pair in cookie_string.split(";"):
        pair_result = _parse_pair(pair)
        if not pair_result or pair_result[1].lower() in _COOKIE_ATTRIBUTES:
            continue
        yield pair_result
