def _fix_zip_filename_casing(input_docx: BinaryIO) -> BinaryIO:
    input_docx.seek(0)
    raw = bytearray(input_docx.read())

    try:
        cd_entries = _read_central_directory(raw)
    except zipfile.BadZipFile:
        input_docx.seek(0)
        return input_docx

    patched = False
    for offset, (cd_name, flag_bits) in cd_entries.items():
        if not _verify_local_file_header_signature(raw, offset):
            continue

        local_name = _read_local_filename(raw, offset)
        central_name = _encode_central_name(cd_name, flag_bits)

        if _should_patch_filenames(local_name, central_name):
            _patch_filename(raw, offset, central_name)
            patched = True

    if patched:
        return BytesIO(bytes(raw))
    input_docx.seek(0)
    return input_docx


def _read_central_directory(raw: bytearray) -> dict:
    with zipfile.ZipFile(BytesIO(raw), "r") as zf:
        return {
            zi.header_offset: (zi.orig_filename, zi.flag_bits)
            for zi in zf.infolist()
        }


def _verify_local_file_header_signature(raw: bytearray, offset: int) -> bool:
    return offset + 30 <= len(raw) and raw[offset : offset + 4] == b"PK\x03\x04"


def _read_local_filename(raw: bytearray, offset: int) -> bytes:
    local_fname_len = struct.unpack_from("<H", raw, offset + 26)[0]
    return bytes(raw[offset + 30 : offset + 30 + local_fname_len])


def _encode_central_name(cd_name: str, flag_bits: int) -> bytes:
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
