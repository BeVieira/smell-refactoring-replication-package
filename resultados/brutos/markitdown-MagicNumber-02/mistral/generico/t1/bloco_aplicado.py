from urllib.parse import urlparse, urlunparse, urlsplit, urljoin
from urllib.error import URLError
from urllib.request import pathname2url
from urllib.parse import quote, unquote
from os import path, sep
from os.path import abspath, normpath

def _is_unc_or_device_path(path: str) -> bool:
    return path.startswith(("//", "\\\\")) or path.startswith(("A:", "B:", "C:", "D:", "E:", "F:", "G:", "H:", "I:", "J:", "K:", "L:", "M:", "N:", "O:", "P:", "Q:", "R:", "S:", "T:", "U:", "V:", "W:", "X:", "Y:", "Z:"))

def _unquote_to_bytes(s: str) -> bytes:
    return unquote(s).encode('utf-8')

def file_uri_to_path(file_uri: str) -> tuple[str | None, str]:
    parsed = urlparse(file_uri)
    if parsed.scheme != "file":
        raise ValueError(f"Not a file URL: {file_uri}")

    decoded_path = _unquote_to_bytes(parsed.path).replace(b"\\", b"/")
    if decoded_path.startswith(b"//"):
        raise ValueError(
            f"Unsupported file URI: {file_uri}. "
            "UNC and Windows device paths are not supported."
        )

    split_path = urlsplit(decoded_path)
    netloc = split_path.netloc if split_path.netloc else None
    path = pathname2url(normpath(abspath(split_path.path)))

    if os.name == "nt" and path[:1] in (b"/", b"\\"):
        path = path[1:]

    if _is_unc_or_device_path(path):
        raise ValueError(
            f"Unsupported file URI: {file_uri}. "
            "UNC and Windows device paths are not supported."
        )

    return netloc, path
