from urllib.parse import urlparse, urlunparse, urlsplit, urljoin
from re import split

def host(url: str) -> str | None:
    parsed_url = urlsplit(url)
    return parsed_url.netloc if parsed_url.netloc else None

def page_url(url: str) -> str | None:
    if not url.lower().startswith(('http://', 'https://', 'ws://', 'wss://')):
        return None
    parsed_url = urlparse(url)
    host_ = host(url)
    if not host_:
        return None
    path_ = parsed_url.path
    path_parts = split(r'[?;]', path_, maxsplit=1)
    if len(path_parts) > 1:
        path_ = path_parts[0]
    path_ = path_[::-1].partition(b'/')[0][::-1] + b'/'
    if len(path_) > 4096:
        path_ = path_[0:4096]
    return urlunparse(urlparse(f"http://{host_}")._replace(path=path_))
