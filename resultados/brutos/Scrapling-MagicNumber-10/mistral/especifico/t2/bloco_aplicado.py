GZIP_MAGIC = (b'\x1f\x8b',)
GUNZIP_MAX_SIZE = 2 ** 31 - 1

def _decompress(body: bytes, content_type: Optional[str]) -> bytes:
    gzip_magic = (b'\x1f\x8b',)
    GUNZIP_MAX_SIZE = 2 ** 31 - 1

    if (content_type and ("gzip" in content_type.lower())) or (body[:2] in gzip_magic):
        out = bytearray()
        try:
            with gzip.GzipFile(fileobj=io.BytesIO(body)) as f:
                while chunk := f.read(8192):
                    out.extend(chunk)
                    if len(out) > GUNZIP_MAX_SIZE:
                        raise OSError(f"gzip output exceeds {GUNZIP_MAX_SIZE} bytes")
        except (gzip.BadGzipFile, gzip.GzipFileError) as e:
            raise BadGzipFile(str(e)) from e
        return bytes(out)
    return body
