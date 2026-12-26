from zipfile import ZipFile, BadZipFile
from io import BytesIO
import struct
from functools import reduce

class ZipFilenameCasingFix:
    def __init__(self):
        self.get_cd_entries = self._get_cd_entries
        self.is_zip_header = self._is_zip_header
        self.get_local_filename_len = self._get_local_filename_len
        self.get_local_filename = self._get_local_filename
        self.get_local_filename_encoding = self._get_local_filename_encoding
        self.patch_filename = self._patch_filename

    def _get_cd_entries(self, raw: bytes) -> dict[int, tuple[str, int]]:
        return {
            zi.header_offset: (zi.orig_filename, zi.flag_bits)
            for zi in ZipFile(BytesIO(raw), "r").infolist()
        }

    def _is_zip_header(self, raw: bytes, offset: int) -> bool:
        return offset + 30 <= len(raw) and raw[offset : offset + 4] == b"PK\x03\x04"

    def _get_local_filename_len(self, raw: bytes, offset: int) -> int:
        return struct.unpack_from("<H", raw, offset + 26)[0]

    def _get_local_filename(self, raw: bytes, offset: int) -> bytes:
        return raw[offset + 30 : offset + 30 + self._get_local_filename_len(raw, offset)]

    def _get_local_filename_encoding(self, flag_bits: int) -> str:
        return "utf-8" if flag_bits & 0x800 else "cp437"

    def _patch_filename(self, raw: bytes, offset: int, central_name: bytes) -> bytes:
        local_name = self._get_local_filename(raw, offset)
        if (
            local_name != central_name
            and len(local_name) == len(central_name)
            and local_name.lower() == central_name.lower()
        ):
            return raw[:offset] + central_name + raw[offset + len(local_name):]
        return raw

    def fix_zip_filename_casing(self, input_docx: BinaryIO) -> BinaryIO:
        input_docx.seek(0)
        raw = bytearray(input_docx.read())

        cd_entries = self.get_cd_entries(raw)
        patched = False
        for offset in sorted(cd_entries.keys()):
            if not self.is_zip_header(raw, offset):
                continue

            local_fname_len = self._get_local_filename_len(raw, offset)
            if offset + 30 + local_fname_len > len(raw):
                continue

            local_name = self._get_local_filename(raw, offset)
            central_name = cd_entries[offset][0].encode(self._get_local_filename_encoding(cd_entries[offset][1]))

            raw = self._patch_filename(raw, offset, central_name)
            patched = True

        if patched:
            return BytesIO(bytes(raw))
        input_docx.seek(0)
        return input_docx
