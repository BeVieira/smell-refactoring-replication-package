    PROPERTIES_STREAM = b'Properties'
    PROPERTIES_HEADER_SIZE = 32
    PROPERTY_ENTRY_SIZE = struct.calcsize("<QII")

    PROPERTY_ENTRY_TAG_SIZE, PROPERTY_ENTRY_VALUE_SIZE = PROPERTY_ENTRY_SIZE - 8, PROPERTY_ENTRY_SIZE

    PT_LONG = 0x00000002

    def _get_long_properties(self, msg: Any) -> Dict[int, int]:
        """Helper to read the message's PT_LONG properties, keyed by property id.

        Fixed-width properties carry no stream of their own: they sit in the
        message's property stream, whose entries are 8 bytes of tag, flags and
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

        offset = PROPERTIES_HEADER_SIZE
        while offset + PROPERTY_ENTRY_SIZE <= len(data):
            entry = data[offset : offset + PROPERTY_ENTRY_SIZE]
            offset += PROPERTY_ENTRY_SIZE
            tag, _flags, value = struct.unpack("<" + str(PROPERTY_ENTRY_TAG_SIZE) + "Q" + str(PROPERTY_ENTRY_VALUE_SIZE), entry)
            if tag & 0xFFFF0000 == PT_LONG:
                properties[tag >> 16] = value
        return properties
