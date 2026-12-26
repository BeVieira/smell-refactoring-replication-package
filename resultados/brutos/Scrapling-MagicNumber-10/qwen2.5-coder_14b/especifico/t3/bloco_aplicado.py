def _decompress(body: bytes, content_type: Optional[str]) -> bytes:
    """Gunzip `body` when the content-type or the magic bytes say it's gzipped, capped against gzip bombs."""
    GZIP_CHUNK_SIZE = 8192
    GZIP_MAGIC_NUMBER = 2

    if (content_type and ("gzip" in content_type.lower())) or (body[:GZIP_MAGIC_NUMBER] == _GZIP_MAGIC):
        out = bytearray()
        try:
            with GzipFile(fileobj=BytesIO(body)) as f:
                while chunk := f.read1(GZIP_CHUNK_SIZE):
                    out.extend(chunk)
                    if len(out) > _GUNZIP_MAX_SIZE:
                        raise OSError(f"gzip output exceeds {_GUNZIP_MAX_SIZE} bytes")
        except (EOFError, ZlibError) as e:
            raise BadGzipFile(str(e)) from e
        return bytes(out)
    return body
