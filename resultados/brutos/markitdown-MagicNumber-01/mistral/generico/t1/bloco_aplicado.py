from codecs import getincrementaldecoder, UnicodeDecodeError
from io import BinaryIO

class Utf8SplitCharsetSampleReader:
    def __init__(self, decoder=codecs.getincrementaldecoder("utf-8", errors="strict")):
        self.decoder = decoder
        self.suffix = b''

    def read(self, file_stream: BinaryIO) -> bytes:
        sample = file_stream.read(65536)
        if len(sample) < 65536:
            return sample

        try:
            self.decoder.decode(sample, final=False)
            if not self.decoder.getstate()[0]:
                return sample

            while True:
                chunk = file_stream.read(1)
                if not chunk:
                    break
                self.suffix += chunk
                self.decoder.decode(chunk, final=False)
                if not self.decoder.getstate()[0]:
                    return sample + self.suffix
        except UnicodeDecodeError:
            pass

        return sample
