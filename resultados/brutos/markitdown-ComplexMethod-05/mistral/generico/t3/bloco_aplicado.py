def _fix_zip_filename_casing(input_docx: BinaryIO) -> BinaryIO:
    def _get_cd_entries(raw):
        cd_entries = {}
        try:
            with zipfile.ZipFile(BytesIO(raw), "r") as zf:
                cd_entries = {zi.header_offset: (zi.orig_filename, zi.flag_bits) for zi in zf.infolist()}
        except zipfile.BadZipFile:
            pass
        return cd_entries

    input_docx.seek(0)
    raw = bytearray(input_docx.read())
    cd_entries = _get_cd_entries(raw)

    patched = False
    for offset, (cd_name, flag_bits) in cd_entries.items():
        if not _is_valid_offset(offset, len(raw), raw):
            continue

        local_fname_len = _get_local_fname_len(offset, raw)
        if local_fname_len is None:
            continue

        local_name = _get_local_name(offset, local_fname_len, raw)
        central_name = cd_name.encode("utf-8" if flag_bits & 0x800 else "cp437")

        if _are_names_equal_but_case_different(local_name, central_name):
            _patch_name(offset, local_fname_len, central_name, raw)
            patched = True

    if patched:
        return BytesIO(bytes(raw))
    input_docx.seek(0)
    return input_docx

def _is_valid_offset(offset, length, data):
    return offset + 30 <= length and data[offset : offset + 4] == b"PK\x03\x04"

def _get_local_fname_len(offset, data):
    try:
        return struct.unpack_from("<H", data, offset + 26)[0]
    except struct.error:
        return None

def _get_local_name(offset, length, data):
        return bytes(data[offset + 30 : offset + 30 + length])

def _are_names_equal_but_case_different(local_name, central_name):
        return len(local_name) == len(central_name) and local_name.lower() == central_name.lower()

def _patch_name(offset, length, new_name, data):
    data[offset + 30 : offset + 30 + length] = new_name
