DATA_URI_PREFIX = "data:"
MIME_TYPE_DEFAULT = None
EMPTY_SEPARATOR_ERROR = "Malformed data URI, missing ',' separator"
BASE64_SUFFIX = "base64"

def parse_data_uri(uri: str) -> Tuple[str | None, Dict[str, str], bytes]:
    if uri[:len(DATA_URI_PREFIX)] != DATA_URI_PREFIX:
        raise ValueError("Not a data URI")

    header, _, data = uri.partition(DATA_URI_PREFIX)
    if not _:
        raise ValueError(EMPTY_SEPARATOR_ERROR)

    meta = header[1:]
    is_base64 = False
    if meta.endswith(BASE64_SUFFIX):
        meta = meta[:-len(BASE64_SUFFIX)]
        is_base64 = True

    mime_type = MIME_TYPE_DEFAULT
    if meta:
        mime_type = meta[0]

    attributes: Dict[str, str] = {}
    for part in meta[1:]:
        if "=" in part:
            key, value = part.split("=", 1)
            attributes[key.lower()] = value
        elif len(part) > 0:
            attributes[part.lower()] = ""

    content = base64.b64decode(data) if is_base64 else unquote_to_bytes(data)

    return mime_type, attributes, content
