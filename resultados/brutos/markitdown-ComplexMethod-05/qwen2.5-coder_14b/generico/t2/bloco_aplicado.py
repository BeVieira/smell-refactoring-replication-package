import struct
import zipfile
from io import BytesIO, BinaryIO

def _fix_zip_filename_casing(input_docx: BinaryIO) -> BinaryIO:
    input_docx.seek(0)
    raw = bytearray(input_docx.read())

    try:
        with zipfile.ZipFile(BytesIO(raw), "r") as zf:
            cd_entries = {
                zi.header_offset: (zi.orig_filename, zi.flag_bits)
                for zi in zf.infolist()
            }
    except zipfile.BadZipFile:
        input_docx.seek(0)
        return input_docx

    patched = False
    for offset, (cd_name, flag_bits) in cd_entries.items():
        if not _is_valid_local_file_header(raw, offset):
            continue

        local_fname_len = struct.unpack_from("<H", raw, offset + 26)[0]
        if not _is_valid_filename_length(raw, offset, local_fname_len):
            continue

        local_name = bytes(raw[offset + 30 : offset + 30 + local_fname_len])
        encoding = "utf-8" if flag_bits & 0x800 else "cp437"
        central_name = cd_name.encode(encoding)

        if _should_patch_filenames(local_name, central_name):
            raw[offset + 30 : offset + 30 + local_fname_len] = central_name
            patched = True

    if patched:
        return BytesIO(bytes(raw))
    input_docx.seek(0)
    return input_docx

def _is_valid_local_file_header(raw: bytearray, offset: int) -> bool:
    return offset + 30 <= len(raw) and raw[offset : offset + 4] == b"PK\x03\x04"

def _is_valid_filename_length(raw: bytearray, offset: int, local_fname_len: int) -> bool:
    return offset + 30 + local_fname_len <= len(raw)

def _should_patch_filenames(local_name: bytes, central_name: bytes) -> bool:
    return (
        local_name != central_name
        and len(local_name) == len(central_name)
        and local_name.lower() == central_name.lower()
    )
