_GUNZIP_MAX_SIZE = 100 * 1024 * 1024  # 100 MB
_GZIP_MAGIC = b'\x1f\x8b'
_READ_CHUNK_SIZE = 8192  # 8 KB


def _decompress(body: bytes, content_type: Optional[str]) -> bytes:
    """Gunzip `body` when the content-type or the magic bytes say it's gzipped, capped against gzip bombs."""
    if (content_type and ("gzip" in content_type.lower())) or (body[:2] == _GZIP_MAGIC):
        out = bytearray()
        try:
            with GzipFile(fileobj=BytesIO(body)) as f:
                while chunk := f.read1(_READ_CHUNK_SIZE):
                    out.extend(chunk)
                    if len(out) > _GUNZIP_MAX_SIZE:
                        raise OSError(f"gzip output exceeds {_GUNZIP_MAX_SIZE} bytes")
        except (EOFError, ZlibError) as e:
            raise BadGzipFile(str(e)) from e
        return bytes(out)
    return body
