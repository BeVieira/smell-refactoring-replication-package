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
            if tag & 0xFFFF == PT_LONG:
                properties[tag >> 16] = value
            offset += PROPERTY_ENTRY_SIZE

        return properties
