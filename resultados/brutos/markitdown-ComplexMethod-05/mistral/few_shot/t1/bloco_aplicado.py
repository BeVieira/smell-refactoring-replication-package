def _fix_zip_filename_casing(input_docx: BinaryIO) -> BinaryIO:
    input_docx.seek(0)
    raw = bytearray(input_docx.read())

    def _get_cd_entries(raw):
        try:
            with zipfile.ZipFile(BytesIO(raw), "r") as zf:
                return {zi.header_offset: (zi.orig_filename, zi.flag_bits) for zi in zf.infolist()}
        except zipfile.BadZipFile:
            return {}

    cd_entries = _get_cd_entries(raw)
    patched = False

    def _patch_filename(offset, cd_name, flag_bits):
        # Verify local file header signature
        if offset + 30 > len(raw) or raw[offset : offset + 4] != b"PK\x03\x04":
            return

        local_fname_len = struct.unpack_from("<H", raw, offset + 26)[0]
        if offset + 30 + local_fname_len > len(raw):
            return

        local_name = bytes(raw[offset + 30 : offset + 30 + local_fname_len])
        central_name = cd_name.encode("utf-8" if flag_bits & 0x800 else "cp437")

        if (
            local_name != central_name
            and len(local_name) == len(central_name)
            and local_name.lower() == central_name.lower()
        ):
            raw[offset + 30 : offset + 30 + local_fname_len] = central_name
            patched = True

    for offset, (cd_name, flag_bits) in cd_entries.items():
        _patch_filename(offset, cd_name, flag_bits)

    if patched:
        return BytesIO(bytes(raw))
    input_docx.seek(0)
    return input_docx
