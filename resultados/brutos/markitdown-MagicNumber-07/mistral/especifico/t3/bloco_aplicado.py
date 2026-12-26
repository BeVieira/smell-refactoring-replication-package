    LONG_PROPERTY_ID = olefile.constants.PT_LONG
    PROPERTIES_STREAM = b'Properties'
    PROPERTIES_ENTRY_TAG = LONG_PROPERTY_ID << 16
    PROPERTIES_ENTRY_SIZE = 12
    PROPERTIES_HEADER_SIZE = 32

    PROPERTIES_ENTRY_TAG_OFFSET = 0
    PROPERTIES_ENTRY_FLAGS_OFFSET = 1
    PROPERTIES_ENTRY_VALUE_OFFSET = 8

    LONG_PROPERTY_TAG_MASK = 0xFFFF0000

    def _get_long_properties(self, msg: Any) -> Dict[int, int]:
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
            tag = struct.unpack("<I", entry[PROPERTIES_ENTRY_TAG_OFFSET : PROPERTIES_ENTRY_TAG_OFFSET + 4])[0]
            flags = struct.unpack("<I", entry[PROPERTIES_ENTRY_FLAGS_OFFSET : PROPERTIES_ENTRY_FLAGS_OFFSET + 4])[0]
            value = struct.unpack("<I", entry[PROPERTIES_ENTRY_VALUE_OFFSET : PROPERTIES_ENTRY_VALUE_OFFSET + 4])[0]
            if (tag & LONG_PROPERTY_TAG_MASK) == PROPERTIES_ENTRY_TAG:
                properties[tag >> 16] = value
        return properties
