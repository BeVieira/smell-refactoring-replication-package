SUPPORTED_SCHEMES = ("file",)
UNC_OR_DEVICE_PATH_PREFIXES = ("//", "/\\")

def file_uri_to_path(file_uri: str) -> Tuple[str | None, str]:
    parsed = urlparse(file_uri)
    if parsed.scheme not in SUPPORTED_SCHEMES:
        raise ValueError(f"Not a supported file URL: {file_uri}")

    decoded_path = unquote_to_bytes(parsed.path).replace(b"\\", b"/")
    if decoded_path.startswith(UNC_OR_DEVICE_PATH_PREFIXES):
        raise ValueError(
            f"Unsupported file URI: {file_uri}. "
            "UNC and Windows device paths are not supported."
        )

    netloc = parsed.netloc if parsed.netloc else None
    path = url2pathname(parsed.path)

    if os.name == "nt":
        path = path[1:] if path[:1] in "/\\" and path[2:3] == ":" else path

    path = os.path.abspath(path)

    if _is_unc_or_device_path(path):
        raise ValueError(
            f"Unsupported file URI: {file_uri}. "
            "UNC and Windows device paths are not supported."
        )

    return netloc, path

def _is_unc_or_device_path(path: str) -> bool:
    return path.startswith(UNC_OR_DEVICE_PATH_PREFIXES)
