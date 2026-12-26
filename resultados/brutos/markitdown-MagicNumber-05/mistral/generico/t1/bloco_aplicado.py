from zipfile import ZipFile, BadZipFile
from io import BytesIO
import struct
import functools

def fix_zip_filename_casing(input_docx: BinaryIO) -> BinaryIO:
    def _get_cd_entries(raw: bytes) -> dict[int, tuple[str, int]]:
        with ZipFile(BytesIO(raw), "r") as zf:
            return {
                zi.header_offset: (zi.orig_filename, zi.flag_bits)
                for zi in zf.infolist()
            }

    def _is_zip_header(raw: bytes, offset: int) -> bool:
        return offset + 30 <= len(raw) and raw[offset : offset + 4] == b"PK\x03\x04"

    def _get_local_filename_len(raw: bytes, offset: int) -> int:
        return struct.unpack_from("<H", raw, offset + 26)[0]

    def _get_local_filename(raw: bytes, offset: int) -> bytes:
        return raw[offset + 30 : offset + 30 + _get_local_filename_len(raw, offset)]

    def _get_local_filename_encoding(flag_bits: int) -> str:
        return "utf-8" if flag_bits & 0x800 else "cp437"

    def _patch_filename(raw: bytes, offset: int, central_name: bytes) -> bytes:
        local_name = _get_local_filename(raw, offset)
        if (
            local_name != central_name
            and len(local_name) == len(central_name)
            and local_name.lower() == central_name.lower()
        ):
            return raw[:offset] + central_name + raw[offset + len(local_name):]
        return raw

    input_docx.seek(0)
    raw = bytearray(input_docx.read())

    cd_entries = _get_cd_entries(raw)
    patched = False
    for offset in sorted(cd_entries.keys()):
        if not _is_zip_header(raw, offset):
            continue

        local_fname_len = _get_local_filename_len(raw, offset)
        if offset + 30 + local_fname_len > len(raw):
            continue

        local_name = _get_local_filename(raw, offset)
        central_name = cd_entries[offset][0].encode(_get_local_filename_encoding(cd_entries[offset][1]))

        raw = _patch_filename(raw, offset, central_name)
        patched = True

    if patched:
        return BytesIO(bytes(raw))
    input_docx.seek(0)
    return input_docx
