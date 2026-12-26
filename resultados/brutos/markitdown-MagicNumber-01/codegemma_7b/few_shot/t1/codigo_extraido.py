CHARSET_SAMPLE_SIZE = 65536


def _read_charset_sample(file_stream: BinaryIO) -> bytes:
    """Read a 64 KiB sample, completing a trailing split UTF-8 character."""
    sample = file_stream.read(CHARSET_SAMPLE_SIZE)
    if len(sample) < CHARSET_SAMPLE_SIZE:
        return sample

    decoder = codecs.getincrementaldecoder("utf-8")(errors="strict")
    try:
        decoder.decode(sample, final=False)
        if not decoder.getstate()[0]:
            return sample

        suffix = b""
        for _ in range(3):
            chunk = file_stream.read(1)
            if not chunk:
                break
            suffix += chunk
            decoder.decode(chunk, final=False)
            if not decoder.getstate()[0]:
                return sample + suffix
    except UnicodeDecodeError:
        # Leave invalid UTF-8 unchanged for the existing charset detector.
        pass

    return sample
