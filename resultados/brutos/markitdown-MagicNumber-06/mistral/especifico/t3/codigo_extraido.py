def exiftool_metadata(
    file_stream: BinaryIO,
    *,
    exiftool_path: Union[str, None],
) -> Dict[str, Any]:
    if not exiftool_path:
        return {}

    try:
        version_output = subprocess.run(
            [exiftool_path, "-ver"],
            capture_output=True,
            text=True,
            check=True
        ).stdout.strip()
        min_exiftool_version = _parse_exiftool_version(version_output)
    except (OSError, subprocess.CalledProcessError, ValueError) as e:
        raise RuntimeError("Failed to verify ExifTool version.") from e

    if min_exiftool_version < (12, 24):
        raise RuntimeError(
            f"ExifTool version {version_output} is vulnerable to CVE-2021-22204. "
            "Please upgrade to version 12.24 or later."
        )

    cur_pos = file_stream.tell()

    try:
        output = subprocess.run(
            [exiftool_path, "-json", "-"],
            input=file_stream.read(),
            capture_output=True,
            text=False
        ).stdout

        return json.loads(
            output.decode("utf-8"),
            object_hook=_json_dict_to_list
        )[0]
    except OSError as e:
        raise RuntimeError(f"Failed to invoke exiftool at {exiftool_path}: {e}") from e
    finally:
        file_stream.seek(cur_pos)

def _parse_exiftool_version(version_output: str) -> Tuple[int, int]:
    version_parts = version_output.split('.')
    return int(version_parts[0]), int(version_parts[1])

def _json_dict_to_list(d):
    return [d]
