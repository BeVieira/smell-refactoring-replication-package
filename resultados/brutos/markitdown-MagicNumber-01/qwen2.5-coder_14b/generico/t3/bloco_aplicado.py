import codecs
from typing import BinaryIO

def _read_charset_sample(file_stream: BinaryIO) -> bytes:
    """Read a 64 KiB sample, completing a trailing split UTF-8 character."""
    SAMPLE_SIZE = 64 * 1024
    sample = file_stream.read(SAMPLE_SIZE)
    if len(sample) < SAMPLE_SIZE:
        return sample

    decoder = codecs.getincrementaldecoder("utf-8")(errors="strict")
    try:
        decoder.decode(sample, final=False)
        if not decoder.getstate()[0]:
            return sample

        suffix = _complete_trailing_utf8(file_stream, decoder)
        if suffix:
            return sample + suffix
    except UnicodeDecodeError:
        # Leave invalid UTF-8 unchanged for the existing charset detector.
        pass

    return sample

def _complete_trailing_utf8(file_stream: BinaryIO, decoder) -> bytes:
    suffix = b""
    for _ in range(3):
        chunk = file_stream.read(1)
        if not chunk:
            break
        suffix += chunk
        decoder.decode(chunk, final=False)
        if not decoder.getstate()[0]:
            return suffix
    return b""
