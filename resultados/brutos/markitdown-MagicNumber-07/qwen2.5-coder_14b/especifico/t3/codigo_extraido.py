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

        offset = PROPERTIES_HEADER_SIZE
        while offset + PROPERTY_ENTRY_SIZE <= len(data):
            entry = data[offset : offset + PROPERTY_ENTRY_SIZE]
            offset += PROPERTY_ENTRY_SIZE
            tag, _flags, value = struct.unpack("<III", entry[:12])
            if tag & self._get_pt_long_mask() == PT_LONG:
                properties[tag >> self._get_pt_long_shift()] = value
        return properties

    def _get_pt_long_mask(self) -> int:
        return self._MAGIC_NUMBER_65535

    def _get_pt_long_shift(self) -> int:
        return self._MAGIC_NUMBER_16

    _MAGIC_NUMBER_65535 = 0xFFFF
    _MAGIC_NUMBER_16 = 16
