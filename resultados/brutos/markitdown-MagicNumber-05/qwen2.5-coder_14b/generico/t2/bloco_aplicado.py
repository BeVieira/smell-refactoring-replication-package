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
        if offset + CD_HEADER_SIZE > len(raw) or raw[offset : offset + LOCAL_FILE_HEADER_SIGNATURE_SIZE] != LOCAL_FILE_HEADER_SIGNATURE:
            continue

        local_fname_len = struct.unpack_from("<H", raw, offset + LOCAL_FILE_NAME_LENGTH_OFFSET)[0]
        if offset + CD_HEADER_SIZE + local_fname_len > len(raw):
            continue

        local_name = bytes(raw[offset + CD_HEADER_SIZE : offset + CD_HEADER_SIZE + local_fname_len])
        encoding = "utf-8" if flag_bits & 0x800 else "cp437"
        central_name = cd_name.encode(encoding)

        if (
            local_name != central_name
            and len(local_name) == len(central_name)
            and local_name.lower() == central_name.lower()
        ):
            raw[offset + CD_HEADER_SIZE : offset + CD_HEADER_SIZE + local_fname_len] = central_name
            patched = True

    if patched:
        return BytesIO(bytes(raw))
    input_docx.seek(0)
    return input_docx

# Constants
CD_HEADER_SIZE = 30
LOCAL_FILE_HEADER_SIGNATURE_SIZE = 4
LOCAL_FILE_NAME_LENGTH_OFFSET = 26
LOCAL_FILE_HEADER_SIGNATURE = b"PK\x03\x04"
