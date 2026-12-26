    PT_LONG = 0x0003
    PROPERTY_ENTRY_SIZE = 16
    PROPERTIES_HEADER_SIZE = 32
    PROPERTIES_STREAM = "1Table"

    def _get_long_properties(self, msg: Any) -> Dict[int, int]:
        """Helper to read the message's PT_LONG properties, keyed by property id.

        Fixed-width properties carry no stream of their own: they sit in the
        message's property stream, whose entries are 16 bytes of tag, flags and
        value, following a 32-byte header for a top-level message.
        """
        assert olefile is not None
        assert isinstance(msg, olefile.OleFileIO)

        properties: Dict[int, int] = {}
        try:
            if not msg.exists(PROPERTIES_STREAM):
                return properties
            data = msg.openstream(PROPERTIES_STREAM).read()
        except Exception:
            return properties

        offset = self.PROPERTIES_HEADER_SIZE
        while offset + self.PROPERTY_ENTRY_SIZE <= len(data):
            entry = data[offset : offset + self.PROPERTY_ENTRY_SIZE]
            offset += self.PROPERTY_ENTRY_SIZE
            tag, _flags, value = struct.unpack("<III", entry[:12])
            if tag & 0xFFFF == self.PT_LONG:
                properties[tag >> 16] = value
        return properties
