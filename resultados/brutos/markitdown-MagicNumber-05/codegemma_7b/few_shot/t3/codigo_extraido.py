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

    def fix_filename(filename):
        local_name = filename.encode(ZIP_FILENAME_ENCODING)
        central_name = cd_entries[filename.header_offset][0].encode(ZIP_FILENAME_ENCODING)

        if local_name != central_name and len(local_name) == len(central_name) and local_name.lower() == central_name.lower():
            return central_name
        return filename.encode(ZIP_FILENAME_ENCODING)

    patched = False
    for filename in zf.infolist():
        filename.filename = fix_filename(filename)
        patched = True

    if patched:
        return BytesIO(bytes(zipfile.ZipFile([filename], mode="w").read()))
    input_docx.seek(0)
    return input_docx
