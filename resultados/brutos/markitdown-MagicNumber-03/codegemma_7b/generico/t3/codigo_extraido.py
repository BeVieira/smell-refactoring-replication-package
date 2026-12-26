from typing import Tuple, Dict
import base64
from urllib.parse import unquote_to_bytes

def parse_data_uri(uri: str) -> Tuple[str | None, Dict[str, str], bytes]:
    if not uri.startswith("data:"):
        raise ValueError("Not a data URI")

    header, _, data = uri.split(",", 2)
    if not data:
        raise ValueError("Malformed data URI, missing ',' separator")

    meta = header[5:]  # Strip 'data:'
    parts = meta.split(";")

    mime_type = None
    is_base64 = False

    for part in parts:
        if part.lower() == "base64":
            is_base64 = True
            break
        elif not mime_type:
            mime_type = part

    attributes: Dict[str, str] = {}
    for part in parts:
        if "=" in part:
            key, value = part.split("=", 1)
            attributes[key.lower()] = value
        else:
            attributes[part.lower()] = ""

    content = base64.b64decode(data) if is_base64 else unquote_to_bytes(data)

    return mime_type, attributes, content
