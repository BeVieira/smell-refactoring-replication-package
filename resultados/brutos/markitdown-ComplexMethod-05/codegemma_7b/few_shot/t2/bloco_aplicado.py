def _fix_zip_filename_casing(input_docx: BinaryIO) -> BinaryIO:
    """
    Fix ZIP files where local file header filenames differ in casing
    from the central directory filenames.
    """
    try:
        with zipfile.ZipFile(BytesIO(input_docx.read()), "r") as zf:
            cd_entries = {
                zi.header_offset: (zi.orig_filename, zi.flag_bits)
                for zi in zf.infolist()
            }
    except zipfile.BadZipFile:
        return input_docx

    patched = False
    for offset, (cd_name, flag_bits) in cd_entries.items():
        if not _is_valid_zip_header(input_docx, offset):
            continue

        local_name = _get_filename(input_docx, offset)
        central_name = cd_name.encode("utf-8" if flag_bits & 0x800 else "cp437")

        if local_name != central_name and len(local_name) == len(central_name) and local_name.lower() == central_name.lower():
            _patch_filename(input_docx, offset, central_name)
            patched = True

    if patched:
        return BytesIO(input_docx.getvalue())
    return input_docx

def _is_valid_zip_header(input_docx: BinaryIO, offset: int) -> bool:
    if offset + 30 > len(input_docx.getvalue()) or input_docx.getvalue()[offset : offset + 4] != b"PK\x03\x04":
        return False
    local_fname_len = struct.unpack_from("<H", input_docx.getvalue(), offset + 26)[0]
    return offset + 30 + local_fname_len <= len(input_docx.getvalue())

def _get_filename(input_docx: BinaryIO, offset: int) -> bytes:
    local_fname_len = struct.unpack_from("<H", input_docx.getvalue(), offset + 26)[0]
    return input_docx.getvalue()[offset + 30 : offset + 30 + local_fname_len]

def _patch_filename(input_docx: BinaryIO, offset: int, central_name: bytes) -> None:
    local_fname_len = struct.unpack_from("<H", input_docx.getvalue(), offset + 26)[0]
    input_docx.seek(offset + 30)
    input_docx.write(central_name)
    input_docx.seek(offset + 30 + local_fname_len)
