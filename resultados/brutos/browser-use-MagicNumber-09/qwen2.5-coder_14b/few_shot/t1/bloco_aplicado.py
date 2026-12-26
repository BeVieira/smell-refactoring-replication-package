MAX_URL_LENGTH = 4096


def page_url(url: Any) -> str | None:
    """scheme://host/path of an http(s) or ws(s) URL: no user, password, port, path parameters (;jsessionid=...), query
    or fragment; the host as host() sends it (a tunnel or preview deploy as its provider). None for any other URL. The
    path is cut to 4096 characters here, to MAX_URL after scrub()."""
    h = host(url)
    if h is None:
        return None
    u = parse_url(str(url))
    if u is None:
        return None
    return f'{u.scheme}://{f"[{h}]" if ":" in h else h}{re.split(r"[?;]", u.path, maxsplit=1)[0]}'[:MAX_URL_LENGTH]
