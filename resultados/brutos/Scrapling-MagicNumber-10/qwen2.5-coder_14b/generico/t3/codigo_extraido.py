def _decompress(body: bytes, content_type: Optional[str]) -> bytes:
    """Gunzip `body` when the content-type or the magic bytes say it's gzipped, capped against gzip bombs."""
    GZIP_MAGIC = b'\x1f\x8b'
    GUNZIP_MAX_SIZE = 100 * 1024 * 1024  # 100 MB

    if (content_type and ("gzip" in content_type.lower())) or (body[:2] == GZIP_MAGIC):
        out = bytearray()
        try:
            with GzipFile(fileobj=BytesIO(body)) as f:
                while chunk := f.read1(8192):
                    out.extend(chunk)
                    if len(out) > GUNZIP_MAX_SIZE:
                        raise OSError(f"gzip output exceeds {GUNZIP_MAX_SIZE} bytes")
        except (EOFError, ZlibError) as e:
            raise BadGzipFile(str(e)) from e
        return bytes(out)
    return body
