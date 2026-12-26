from urllib.parse import urlparse

MAX_URL_LENGTH = 4096

def page_url(url: Any) -> str | None:
    """Returns the scheme://host/path of an HTTP(S) or WebSocket(S) URL."""
    parsed_url = urlparse(str(url))
    if not parsed_url.scheme in ("http", "https", "ws", "wss"):
        return None
    host_with_brackets = f"[{parsed_url.hostname}]" if ":" in parsed_url.hostname else parsed_url.hostname
    path = parsed_url.path.split(";", maxsplit=1)[0]
    return f"{parsed_url.scheme}://{host_with_brackets}{path}"[:MAX_URL_LENGTH]

