    PT_LONG = 65535
    PROPERTIES_HEADER_SIZE = 16
    PROPERTY_ENTRY_SIZE = 12

    def _get_long_properties(self, msg: Any) -> Dict[int, int]:
        """Helper to read the message's PT_LONG properties, keyed by property id."""
        if not isinstance(msg, olefile.OleFileIO) or not msg.exists(PROPERTIES_STREAM):
            return {}

        data = msg.openstream(PROPERTIES_STREAM).read()
        properties = {}
        offset = PROPERTIES_HEADER_SIZE

        while offset + PROPERTY_ENTRY_SIZE <= len(data):
            entry = data[offset : offset + PROPERTY_ENTRY_SIZE]
            tag, _, value = struct.unpack("<III", entry[:12])
            if tag & self.PT_LONG == self.PT_LONG:
                properties[tag >> 16] = value
            offset += PROPERTY_ENTRY_SIZE

        return properties
