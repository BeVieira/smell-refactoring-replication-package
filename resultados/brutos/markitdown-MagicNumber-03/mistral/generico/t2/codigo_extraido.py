def parse_data_uri(uri: str) -> tuple[str | None, dict[str, str], bytes]:
    DATA_URI_SEPARATOR = ','
    BASE64_SUFFIX = 'base64'

    def unquote_to_bytes(data: str) -> bytes:
        return data.encode('ascii', 'ignore') if data.startswith('data:text/plain;base64,') else urllib.parse.unquote(data).encode()

    if not uri.startswith('data:'):
        raise ValueError("Not a data URI")

    header, _, data = uri.partition(DATA_URI_SEPARATOR)
    if not _:
        raise ValueError("Malformed data URI, missing ',' separator")

    meta = header[5:]
    parts = meta.split(';')

    is_base64 = BASE64_SUFFIX in parts
    if is_base64:
        parts.remove(BASE64_SUFFIX)

    mime_type = next((part for part in parts if part), None)

    attributes = {k.lower(): v for k, v in (pair.split('=') for pair in parts if pair) if pair}

    content = b64decode(data) if is_base64 else unquote_to_bytes(data)

    return mime_type, attributes, content
