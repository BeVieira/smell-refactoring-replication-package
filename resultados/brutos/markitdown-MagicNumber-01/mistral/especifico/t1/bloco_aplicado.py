CHARSET_SAMPLE_SIZE = 65536

def _read_charset_sample(file_stream: BinaryIO) -> bytes:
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
        pass

    return sample
