from io import BytesIO
from gzip import GzipFile
from zlib import ZlibError

_GZIP_MAGIC = b"\x1f\x8b"
_GUNZIP_MAX_SIZE = 1024 * 1024 * 10

class BadGzipFile(Exception):
    pass

def _decompress(body: bytes, content_type: Optional[str]) -> bytes:
    if (content_type and ("gzip" in content_type.lower())) or (body[:2] == _GZIP_MAGIC):
        try:
            with GzipFile(fileobj=BytesIO(body)) as f:
                return b"".join(iter(lambda: f.read(8192), b""))
        except (EOFError, ZlibError) as e:
            raise BadGzipFile(str(e)) from e
    return body
