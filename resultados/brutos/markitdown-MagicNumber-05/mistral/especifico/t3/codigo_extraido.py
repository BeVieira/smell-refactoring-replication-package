def _fix_zip_filename_casing(input_docx: BinaryIO) -> BinaryIO:
    class ZipFileWrapper:
        def __init__(self, raw: bytes):
            self.raw = raw

        def __getattr__(self, item):
            return lambda: getattr(zipfile.ZipFile(BytesIO(self.raw), "r"), item)

    def get_filename_offset(raw, entry):
        return 26 + struct.calcsize("<H")

    def get_filename_length(raw, offset):
        return struct.unpack_from("<H", raw, offset)[0]

    input_docx.seek(0)
    raw = bytearray(input_docx.read())

    with ZipFileWrapper(raw) as zf:
        cd_entries = {
            zi.header_offset: (zi.orig_filename, zi.flag_bits)
            for zi in zf.infolist()
        }

    patched = False
    for offset, (cd_name, flag_bits) in cd_entries.items():
        if not is_valid_entry_location(raw, offset):
            continue

        local_fname_len = get_filename_length(raw, offset)
        if not is_valid_entry_data_length(raw, offset, local_fname_len):
            continue

        local_name = get_filename_data(raw, offset)
        central_name = cd_name.encode("utf-8" if flag_bits & 0x800 else "cp437")

        if (
            local_name != central_name
            and len(local_name) == len(central_name)
            and local_name.lower() == central_name.lower()
        ):
            set_filename_data(raw, offset, central_name)
            patched = True

    if patched:
        return BytesIO(bytes(raw))
    input_docx.seek(0)
    return input_docx

def is_valid_entry_location(raw, offset):
    return offset + 30 <= len(raw) and raw[offset : offset + 4] == b"PK\x03\x04"

def is_valid_entry_data_length(raw, offset, length):
    return offset + 30 + length <= len(raw)

def get_filename_data(raw, offset):
    return bytes(raw[offset + 30 : offset + 30 + get_filename_length(raw, offset)])

def set_filename_data(raw, offset, new_name):
    raw[offset + 30 : offset + 30 + len(new_name)] = new_name
