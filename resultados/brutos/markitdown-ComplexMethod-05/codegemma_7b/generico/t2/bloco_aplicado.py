import struct
import zipfile
from io import BytesIO
from typing import BinaryIO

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
        if not _is_valid_zip_header(raw, offset):
            continue

        local_name = _get_filename(raw, offset)
        central_name = cd_name.encode("utf-8" if flag_bits & 0x800 else "cp437")

        if local_name != central_name and local_name.lower() == central_name.lower():
            _patch_filename(raw, offset, central_name)
            patched = True

    if patched:
        return BytesIO(bytes(raw))
    return input_docx

def _is_valid_zip_header(raw: bytes, offset: int) -> bool:
    return offset + 30 > len(raw) or raw[offset : offset + 4] == b"PK\x03\x04"

def _get_filename(raw: bytes, offset: int) -> bytes:
    local_fname_len = struct.unpack_from("<H", raw, offset + 26)[0]
    return bytes(raw[offset + 30 : offset + 30 + local_fname_len])

def _patch_filename(raw: bytes, offset: int, central_name: bytes) -> None:
    local_fname_len = len(central_name)
    struct.pack_into("<H", raw, offset + 26, local_fname_len)
    raw[offset + 30 : offset + 30 + local_fname_len] = central_name
