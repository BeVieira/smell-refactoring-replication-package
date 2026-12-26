GZIP_CONTENT_TYPE = "gzip"
GZIP_MAGIC = b'\x1f\x8b'
GUNZIP_MAX_SIZE = 2147483647

def _decompress(body: bytes, content_type: Optional[str]) -> bytes:
    if (content_type and GZIP_CONTENT_TYPE in content_type.lower()) or (body[:2] == GZIP_MAGIC):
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
