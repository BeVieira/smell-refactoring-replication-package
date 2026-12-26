UNC_OR_DEVICE_PATH_PREFIXES = (b"//",)
MAX_PATH_LENGTH = 260

def file_uri_to_path(file_uri: str) -> Tuple[str | None, str]:
    parsed = urlparse(file_uri)
    if parsed.scheme != "file":
        raise ValueError(f"Not a file URL: {file_uri}")

    decoded_path = unquote_to_bytes(parsed.path).replace(b"\\", b"/")
    if any(decoded_path.startswith(prefix) for prefix in UNC_OR_DEVICE_PATH_PREFIXES):
        raise ValueError(
            f"Unsupported file URI: {file_uri}. "
            "UNC and Windows device paths are not supported."
        )

    if len(decoded_path) > MAX_PATH_LENGTH:
        raise ValueError(
            f"Unsupported file URI: {file_uri}. "
            "The maximum path length is {MAX_PATH_LENGTH} bytes."
        )

    netloc = parsed.netloc if parsed.netloc else None
    path = url2pathname(parsed.path)
    if os.name == "nt":
        path = path[1:] if path[:1] in "/\\" and path[2:3] == ":" else path
    path = os.path.abspath(path)

    def _is_unc_or_device_path(path: str) -> bool:
        return any(path.startswith(prefix) for prefix in UNC_OR_DEVICE_PATH_PREFIXES)

    if _is_unc_or_device_path(path):
        raise ValueError(
            f"Unsupported file URI: {file_uri}. "
            "UNC and Windows device paths are not supported."
        )
    return netloc, path
