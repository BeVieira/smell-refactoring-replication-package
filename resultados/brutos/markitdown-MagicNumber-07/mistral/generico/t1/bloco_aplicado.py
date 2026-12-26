    from typing import Dict
    import struct
    from olefile.olefile import OleFileIO, PROPERTIES_STREAM, PROPERTIES_HEADER_SIZE, PROPERTY_ENTRY_SIZE

    class MessageProperties:
        def __init__(self, msg: OleFileIO):
            self.msg = msg
            self.properties = {}

        def _read_properties(self):
            if not self.msg.exists(PROPERTIES_STREAM):
                return

            try:
                data = self.msg.openstream(PROPERTIES_STREAM).read()
            except Exception:
                return

            self._parse_properties(data)

        def _parse_properties(self, data: bytes):
            offset = PROPERTIES_HEADER_SIZE
            while offset + PROPERTY_ENTRY_SIZE <= len(data):
                entry = data[offset : offset + PROPERTY_ENTRY_SIZE]
                offset += PROPERTY_ENTRY_SIZE
                tag, _, value = struct.unpack("<III", entry[:12])
                if tag & 0xFFFF == PT_LONG:
                    self.properties[tag >> 16] = value

        def _get_long_properties(self, msg: OleFileIO) -> Dict[int, int]:
            self._read_properties()
            return self.properties
