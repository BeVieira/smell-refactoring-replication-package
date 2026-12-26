from codecs import getincrementaldecoder, UnicodeDecodeError
from io import BinaryIO

MAX_READ_SIZE = 65536

class Utf8SplitCharsetSampleReader:
    def __init__(self, decoder=codecs.getincrementaldecoder("utf-8", errors="strict")):
        self.decoder = decoder
        self.suffix = b''
        self.current_data = b''

    def read(self, file_stream: BinaryIO) -> bytes:
        self.current_data = file_stream.read(MAX_READ_SIZE)
        if len(self.current_data) < MAX_READ_SIZE:
            return self.current_data

        try:
            self.decoder.decode(self.current_data, final=False)
            if not self.decoder.getstate()[0]:
                return self.current_data

            while True:
                chunk = file_stream.read(1)
                if not chunk:
                    break
                self.suffix += chunk
                self.decoder.decode(chunk, final=False)
                if not self.decoder.getstate()[0]:
                    return self.current_data + self.suffix
        except UnicodeDecodeError:
            pass

        self.current_data += self.suffix
        self.suffix = b''
        return self.current_data
