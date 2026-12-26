import struct
import zipfile
from io import BytesIO, BinaryIO

ZIP_HEADER_LENGTH = 30
ZIP_FILENAME_LENGTH_OFFSET = 26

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
        if offset + ZIP_HEADER_LENGTH > len(input_docx.getvalue()) or input_docx.getvalue()[offset : offset + 4] != b"PK\x03\x04":
            continue

        local_fname_len = struct.unpack_from("<H", input_docx.getvalue(), offset + ZIP_FILENAME_LENGTH_OFFSET)[0]
        if offset + ZIP_HEADER_LENGTH + local_fname_len > len(input_docx.getvalue()):
            continue

        local_name = input_docx.getvalue()[offset + ZIP_HEADER_LENGTH : offset + ZIP_HEADER_LENGTH + local_fname_len]
        central_name = cd_name.encode("utf-8" if flag_bits & 0x800 else "cp437")

        if local_name != central_name and len(local_name) == len(central_name) and local_name.lower() == central_name.lower():
            input_docx.seek(offset + ZIP_HEADER_LENGTH)
            input_docx.write(central_name)
            patched = True

    if patched:
        return input_docx
    return input_docx
