from io import BytesIO
from gzip import GzipFile, BadGzipFile
from typing import Optional

_GZIP_MAGIC = b'\x1f\x8b'
_GUNZIP_MAX_SIZE = 100 * 1024 * 1024  # 100 MB

def _decompress(body: bytes, content_type: Optional[str]) -> bytes:
    """Gunzip `body` when the content-type or the magic bytes say it's gzipped, capped against gzip bombs."""
    if (content_type and "gzip" in content_type.lower()) or body.startswith(_GZIP_MAGIC):
        return _gunzip(body)
    return body

def _gunzip(body: bytes) -> bytes:
    out = bytearray()
    try:
        with GzipFile(fileobj=BytesIO(body)) as f:
            for chunk in iter(lambda: f.read1(8192), b''):
                out.extend(chunk)
                if len(out) > _GUNZIP_MAX_SIZE:
                    raise OSError(f"gzip output exceeds {_GUNZIP_MAX_SIZE} bytes")
    except (EOFError, BadGzipFile) as e:
        raise BadGzipFile(str(e)) from e
    return bytes(out)
