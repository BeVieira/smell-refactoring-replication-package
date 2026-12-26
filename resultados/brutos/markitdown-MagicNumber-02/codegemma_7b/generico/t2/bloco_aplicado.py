from urllib.parse import urlparse, unquote_to_bytes, url2pathname
import os

FILE_URI_PREFIX = "file://"
UNC_PATH_PREFIX = "\\\\"
DEVICE_PATH_PREFIX = "/"

def file_uri_to_path(file_uri: str) -> Tuple[str | None, str]:
    """Convert a file URI to a path, rejecting UNC and Windows device paths."""
    parsed = urlparse(file_uri)
    if parsed.scheme != FILE_URI_PREFIX:
        raise ValueError(f"Not a file URL: {file_uri}")

    decoded_path = unquote_to_bytes(parsed.path).replace(b"\\", b"/")
    if decoded_path.startswith(bUNC_PATH_PREFIX):
        raise ValueError(
            f"Unsupported file URI: {file_uri}. "
            "UNC and Windows device paths are not supported."
        )

    netloc = parsed.netloc if parsed.netloc else None
    path = url2pathname(parsed.path)
    if os.name == "nt" and path[:1] in "/\\" and path[2:3] == ":":
        path = path[1:]
    path = os.path.abspath(path)

    if _is_unc_or_device_path(path):
        raise ValueError(
            f"Unsupported file URI: {file_uri}. "
            "UNC and Windows device paths are not supported."
        )
    return netloc, path

def _is_unc_or_device_path(path: str) -> bool:
    """Internal helper function to check for UNC or device paths."""
    return path.startswith(UNC_PATH_PREFIX) or path.startswith(DEVICE_PATH_PREFIX) and os.path.exists(path)
