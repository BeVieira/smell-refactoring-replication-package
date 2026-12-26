DATA_URI_PREFIX = "data:"
DATA_URI_SEPARATOR = ","
BASE64_IDENTIFIER = "base64"
DEFAULT_MIME_TYPE = "text/plain"


def parse_data_uri(uri: str) -> Tuple[str | None, Dict[str, str], bytes]:
    if uri[:len(DATA_URI_PREFIX)].lower() != DATA_URI_PREFIX:
        raise ValueError("Not a data URI")

    header, _, data = uri.partition(DATA_URI_SEPARATOR)
    if not _:
        raise ValueError("Malformed data URI, missing ',' separator")

    meta = header[len(DATA_URI_PREFIX):]  # Strip 'data:'
    parts = meta.split(";")

    is_base64 = False
    # Ends with base64?
    if parts[-1].lower() == BASE64_IDENTIFIER:
        parts.pop()
        is_base64 = True

    mime_type = None  # Normally this would default to text/plain but we won't assume
    if len(parts) and len(parts[0]) > 0:
        # First part is the mime type
        mime_type = parts.pop(0)

    attributes: Dict[str, str] = {}
    for part in parts:
        # Handle key=value pairs in the middle
        if "=" in part:
            key, value = part.split("=", 1)
            attributes[key.lower()] = value
        elif len(part) > 0:
            attributes[part.lower()] = ""

    content = base64.b64decode(data) if is_base64 else unquote_to_bytes(data)

    return mime_type, attributes, content
