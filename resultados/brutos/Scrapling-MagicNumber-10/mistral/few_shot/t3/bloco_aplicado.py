GZIP_CONTENT_TYPE = "gzip"
GZIP_MAGIC = b'\x1f\x8b'
GUNZIP_MAX_SIZE = int(2 ** 31) - 1

GZIP_MAX_SIZE_HELPER = int(2 ** 31) - 1

def _decompress(body: bytes, content_type: Optional[str]) -> bytes:
    gzip_content_type = GZIP_CONTENT_TYPE.lower()
    gzip_max_size = GZIP_MAX_SIZE_HELPER

    if (content_type and gzip_content_type in content_type) or (body[:2] == GZIP_MAGIC):
        out = bytearray()
        gzip_file = gzip.GzipFile(fileobj=io.BytesIO(body))

        try:
            while chunk := gzip_file.read(8192):
                out.extend(chunk)
                if len(out) > gzip_max_size:
                    raise OSError(f"gzip output exceeds {gzip_max_size} bytes")
        except (EOFError, zlib.error) as e:
            raise BadGzipFile(str(e)) from e
        return bytes(out)
    return body
