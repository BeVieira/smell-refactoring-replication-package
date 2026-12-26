def _decompress(body: bytes, content_type: Optional[str] = None) -> bytes:
    try:
        return zlib.decompress(body, zlib.MAX_WBITS)
    except zlib.error:
        try:
            return gzip.decompress(body)
        except gzip.error:
            return body
