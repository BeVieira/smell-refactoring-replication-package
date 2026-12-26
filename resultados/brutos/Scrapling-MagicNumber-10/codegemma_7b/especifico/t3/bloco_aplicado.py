_GZIP_MAGIC = b"\x1f\x8b"
_GUNZIP_MAX_SIZE = 1024 * 1024
_GUNZIP_CHUNK_SIZE = 4096

def _decompress(body: bytes, content_type: Optional[str]) -> bytes:
    """Gunzip `body` when the content-type or the magic bytes say it's gzipped, capped against gzip bombs."""
    if _is_gzip(body, content_type):
        try:
            with GzipFile(fileobj=BytesIO(body)) as f:
                out = bytearray()
                while chunk := f.read(_GUNZIP_CHUNK_SIZE):
                    out.extend(chunk)
                    if len(out) > _GUNZIP_MAX_SIZE:
                        raise OSError(f"gzip output exceeds {_GUNZIP_MAX_SIZE} bytes")
            return bytes(out)
        except (EOFError, ZlibError) as e:
            raise BadGzipFile(str(e)) from e
    return body

def _is_gzip(body: bytes, content_type: Optional[str]) -> bool:
    """Checks if the given body is gzip encoded based on content-type or magic bytes."""
    return (content_type and ("gzip" in content_type.lower())) or (body[:2] == _GZIP_MAGIC)
