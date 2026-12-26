def _get_cd_entries_and_patch(raw: bytes) -> BinaryIO:
    with zipfile.ZipFile(BytesIO(raw), "r") as zf:
        cd_entries = {
            zi.header_offset: (zi.orig_filename, zi.flag_bits)
            for zi in zf.infolist()
        }
        patched = _patch_zip_filename_casing(cd_entries)

    return BytesIO(bytes(raw)) if not patched else _get_cd_entries_and_patch(raw)

def _patch_zip_filename_casing(cd_entries: dict) -> bool:
    patched = False

    for offset, (cd_name, flag_bits) in cd_entries.items():
        if not _should_patch(offset, cd_entries, flag_bits):
            continue

        local_fname_len = _get_local_fname_len(offset, raw)
        if offset + 30 + local_fname_len > len(raw):
            continue

        local_name = bytes(raw[offset + 30 : offset + 30 + local_fname_len])
        central_name = cd_name.encode("utf-8" if flag_bits & 0x800 else "cp437")

        if (
            local_name != central_name
            and len(local_name) == len(central_name)
            and local_name.lower() == central_name.lower()
        ):
            raw[offset + 30 : offset + 30 + local_fname_len] = central_name
            patched = True

    return patched

def _should_patch(offset: int, cd_entries: dict, flag_bits: int) -> bool:
    return (
        0 < offset + 30
        and offset + 30 < len(raw)
        and raw[offset : offset + 4] == b"PK\x03\x04"
        and offset + 30 + 26 < len(raw)
        and offset + 30 + 26 + 2 < len(raw)
        and cd_entries
    )

def _get_local_fname_len(offset: int, raw: bytes) -> int:
    return struct.unpack_from("<H", raw, offset + 26)[0]
