import struct
import zipfile
from io import BytesIO, BinaryIO

ZIP_HEADER_SIGNATURE = b"PK\x03\x04"
ZIP_FILENAME_ENCODING = "utf-8" if 0x800 else "cp437"

def _fix_zip_filename_casing(input_docx: BinaryIO) -> BinaryIO:
    """
    Fix ZIP files where local file header filenames differ in casing
    from the central directory filenames.
    """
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

    def fix_filename(offset):
        if offset + 30 > len(raw) or raw[offset : offset + 4] != ZIP_HEADER_SIGNATURE:
            return False

        local_fname_len = struct.unpack_from("<H", raw, offset + 26)[0]
        if offset + 30 + local_fname_len > len(raw):
            return False

        local_name = bytes(raw[offset + 30 : offset + 30 + local_fname_len])
        central_name = cd_entries[offset][0].encode(ZIP_FILENAME_ENCODING)

        if local_name != central_name and len(local_name) == len(central_name) and local_name.lower() == central_name.lower():
            raw[offset + 30 : offset + 30 + local_fname_len] = central_name
            return True

        return False

    patched = False
    for offset in cd_entries:
        patched |= fix_filename(offset)

    if patched:
        return BytesIO(bytes(raw))
    input_docx.seek(0)
    return input_docx
