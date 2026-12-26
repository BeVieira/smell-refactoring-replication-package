from typing import Tuple, Dict
import base64
from urllib.parse import unquote_to_bytes

def parse_data_uri(uri: str) -> Tuple[str | None, Dict[str, str], bytes]:
    DATA_URI_PREFIX = "data:"
    DATA_URI_PREFIX_LENGTH = len(DATA_URI_PREFIX)

    if not uri.lower().startswith(DATA_URI_PREFIX):
        raise ValueError("Not a data URI")

    header, _, data = uri.partition(",")
    if not _:
        raise ValueError("Malformed data URI, missing ',' separator")

    meta = header[DATA_URI_PREFIX_LENGTH:]  # Strip 'data:'
    parts = meta.split(";")

    is_base64 = parts[-1].lower() == "base64"
    if is_base64:
        parts.pop()

    mime_type = parts.pop(0) if parts and parts[0] else None

    attributes = {}
    for part in parts:
        if "=" in part:
            key, value = part.split("=", 1)
            attributes[key.lower()] = value
        elif part:
            attributes[part.lower()] = ""

    content = base64.b64decode(data) if is_base64 else unquote_to_bytes(data)

    return mime_type, attributes, content
