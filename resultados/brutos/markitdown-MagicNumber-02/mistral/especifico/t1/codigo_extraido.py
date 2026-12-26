import os
from urllib.parse import urlparse, urlunquote

UNSUPPORTED_SCHEME = "UNC and Windows device paths are not supported."

def file_uri_to_path(file_uri: str) -> Tuple[str | None, str]:
    parsed = urlparse(file_uri)
    if parsed.scheme != "file":
        raise ValueError(f"Not a file URL: {file_uri}")

    decoded_path = urlunquote(parsed.path).replace("/\\", "/").replace("\\", "/")
    if decoded_path.startswith("/"):
        raise ValueError(f"Unsupported file URI: {file_uri}. {UNSUPPORTED_SCHEME}")

    netloc = parsed.netloc if parsed.netloc else None
    path = url2pathname(parsed.path)
    if os.name == "nt" and path[:1] in ("/", "\\") and path[2:3] == ":":
        path = path[1:]
    path = os.path.abspath(path)

    if _is_unc_or_device_path(path):
        raise ValueError(f"Unsupported file URI: {file_uri}. {UNSUPPORTED_SCHEME}")
    return netloc, path

def _is_unc_or_device_path(path: str) -> bool:
    return any(path.startswith(prefix) for prefix in ("//", "\\\\"))
