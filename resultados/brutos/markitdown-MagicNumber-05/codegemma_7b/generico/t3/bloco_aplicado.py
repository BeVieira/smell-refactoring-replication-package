import struct
import zipfile
from io import BytesIO
from typing import BinaryIO

def _fix_zip_filename_casing(input_docx: BinaryIO) -> BinaryIO:
    """
    Fix ZIP files where local file header filenames differ in casing
    from the central directory filenames.
    """
    magic_number_30 = 30
    magic_number_4 = 4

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
        if offset + magic_number_30 > len(raw) or raw[offset : offset + magic_number_4] != b"PK\x03\x04":
            continue

        local_fname_len = struct.unpack_from("<H", raw, offset + 26)[0]
        if offset + magic_number_30 + local_fname_len > len(raw):
            continue

        local_name = bytes(raw[offset + magic_number_30 : offset + magic_number_30 + local_fname_len])
        central_name = cd_name.encode("utf-8" if flag_bits & 0x800 else "cp437")

        if local_name != central_name and len(local_name) == len(central_name) and local_name.lower() == central_name.lower():
            raw[offset + magic_number_30 : offset + magic_number_30 + local_fname_len] = central_name
            patched = True

    if patched:
        return BytesIO(bytes(raw))
    input_docx.seek(0)
    return input_docx
