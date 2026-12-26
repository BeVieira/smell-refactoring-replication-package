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

    patched = _patch_zip_filenames(raw, cd_entries)

    if patched:
        return BytesIO(bytes(raw))
    input_docx.seek(0)
    return input_docx

def _patch_zip_filenames(raw: bytes, cd_entries: dict) -> bool:
    patched = False
    for offset, (cd_name, flag_bits) in cd_entries.items():
        # ... (same logic as in the original code)
        if patched:
            return True
    return patched
