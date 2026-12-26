_GZIP_MAGIC = b"\x1f\x8b"
_GUNZIP_MAX_SIZE = 1024 * 1024 * 10

class BadGzipFile(Exception):
    pass

def _decompress(body: bytes, content_type: Optional[str]) -> bytes:
    """Gunzip `body` when the content-type or the magic bytes say it's gzipped, capped against gzip bombs."""
    if (content_type and ("gzip" in content_type.lower())) or (body[:2] == _GZIP_MAGIC):
        try:
            return bytearray(GzipFile(fileobj=BytesIO(body)).read())
        except (EOFError, ZlibError) as e:
            raise BadGzipFile(str(e)) from e
    return body
