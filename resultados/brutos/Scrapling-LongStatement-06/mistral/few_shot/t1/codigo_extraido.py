def _CookieParser(cookie_string: str) -> Generator[Tuple[str, str], None, None]:
    for pair in cookie_string.split(";"):
        name, separator, value = pair.partition("=")
        name = name.strip()
        if not separator or not name:
            continue
        yield name, value.strip()

        _handle_invalid_value(name, value)
