def _fix_zip_filename_casing(input_docx: BinaryIO) -> BinaryIO:
    """
    Fix ZIP files where local file header filenames differ in casing
    from the central directory filenames.

    Some document generators (e.g. certain Microsoft Word versions,
    legal document systems) produce .docx/.pptx files where the central
    directory records one casing (e.g. 'customXml/item2.xml') but
    the local file headers record another (e.g. 'customXML/item2.xml').
    Python's zipfile module raises BadZipFile when reading such files.

    This function patches local file header filenames to match the
    central directory, which is the authoritative source used by
    zipfile.ZipFile.
    """
    input_docx.seek(0)
    raw = bytearray(input_docx.read())

    # Read the central directory to get authoritative filenames
    try:
        with zipfile.ZipFile(BytesIO(raw), "r") as zf:
            cd_entries = {
                zi.header_offset: (zi.orig_filename, zi.flag_bits)
                for zi in zf.infolist()
            }
    except zipfile.BadZipFile:
        # Can't even read central directory — return as-is, let it fail later
        input_docx.seek(0)
        return input_docx

    patched = False
    for offset, (cd_name, flag_bits) in cd_entries.items():
        if not _is_valid_local_file_header(raw, offset):
            continue

        local_name = _get_local_filename(raw, offset)
        central_name = _get_central_filename(cd_name, flag_bits)

        if _should_patch_filenames(local_name, central_name):
            _patch_filename(raw, offset, central_name)
            patched = True

    if patched:
        return BytesIO(bytes(raw))
    input_docx.seek(0)
    return input_docx

def _is_valid_local_file_header(raw: bytearray, offset: int) -> bool:
    return (
        offset + 30 <= len(raw)
        and raw[offset : offset + 4] == b"PK\x03\x04"
        and offset + 30 + struct.unpack_from("<H", raw, offset + 26)[0] <= len(raw)
    )

def _get_local_filename(raw: bytearray, offset: int) -> bytes:
    local_fname_len = struct.unpack_from("<H", raw, offset + 26)[0]
    return bytes(raw[offset + 30 : offset + 30 + local_fname_len])

def _get_central_filename(cd_name: str, flag_bits: int) -> bytes:
    return cd_name.encode("utf-8" if flag_bits & 0x800 else "cp437")

def _should_patch_filenames(local_name: bytes, central_name: bytes) -> bool:
    return (
        local_name != central_name
        and len(local_name) == len(central_name)
        and local_name.lower() == central_name.lower()
    )

def _patch_filename(raw: bytearray, offset: int, central_name: bytes) -> None:
    local_fname_len = struct.unpack_from("<H", raw, offset + 26)[0]
    raw[offset + 30 : offset + 30 + local_fname_len] = central_name
