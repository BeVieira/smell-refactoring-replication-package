DATA_URI_PREFIX = "data:"
BASE64_SUFFIX = "base64"

SEPARATOR = ','
META_DELIMITER = ';'

def parse_data_uri(uri: str) -> Tuple[str | None, Dict[str, str], bytes]:
    if uri[:len(DATA_URI_PREFIX)] != DATA_URI_PREFIX:
        raise ValueError("Not a data URI")

    header, _, data = uri.partition(SEPARATOR)
    if not _:
        raise ValueError("Malformed data URI, missing ',' separator")

    meta = header[len(DATA_URI_PREFIX):]  # Strip 'data:'
    parts = meta.split(META_DELIMITER)

    is_base64 = False
    if parts and parts[-1].lower() == BASE64_SUFFIX:
        parts.pop()
        is_base64 = True

    mime_type = None
    if parts and len(parts[0]) > 0:
        mime_type = parts.pop(0)

    attributes: Dict[str, str] = {}
    for part in parts:
        if "=" in part:
            key, value = part.split("=", 1)
            attributes[key.lower()] = value
        elif len(part) > 0:
            attributes[part.lower()] = ""

    content = base64.b64decode(data) if is_base64 else unquote_to_bytes(data)

    return mime_type, attributes, content
