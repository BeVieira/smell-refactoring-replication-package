def _read_charset_sample(file_stream: BinaryIO) -> bytes:
    """Read a 64 KiB sample, completing a trailing split UTF-8 character."""
    sample_size = 64 * 1024
    sample = file_stream.read(sample_size)

    if len(sample) < sample_size:
        return sample

    decoder = codecs.getincrementaldecoder("utf-8")(errors="strict")
    try:
        decoder.decode(sample, final=False)
        if not decoder.getstate()[0]:
            return sample

        suffix = b""
        while True:
            chunk = file_stream.read(1)
            if not chunk:
                break
            suffix += chunk
            decoder.decode(chunk, final=False)
            if not decoder.getstate()[0]:
                return sample + suffix
    except UnicodeDecodeError:
        pass

    return sample
