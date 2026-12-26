import gzip
import io
import sys
from typing import Optional
from zlib import error as ZlibError

_GZIP_MAGIC = b'\x1f\x8b'
_GUNZIP_MAX_SIZE = int(1e9)

class BadGzipFile(Exception):
    pass

def decompress(body: bytes, content_type: Optional[str]) -> bytes:
    if is_gzip(content_type) or body.startswith(_GZIP_MAGIC):
        with gzip.GzipFile(fileobj=io.BytesIO(body)) as f:
            try:
                decompressed = f.read(8192)
                if decompressed and len(decompressed) > _GUNZIP_MAX_SIZE:
                    raise BadGzipFile(f"gzip output exceeds {_GUNZIP_MAX_SIZE} bytes")
                return decompressed if not decompressed else decompress(decompressed, content_type)
            except (ZlibError, EOFError) as e:
                raise BadGzipFile(str(e)) from e
    return body

def is_gzip(content_type: Optional[str]) -> bool:
    return content_type and "gzip" in content_type.lower()
