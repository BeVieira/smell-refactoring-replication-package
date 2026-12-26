EXIFTOOL_MIN_VERSION = (12, 24)


def exiftool_metadata(
    file_stream: BinaryIO,
    *,
    exiftool_path: Union[str, None],
) -> Any:  # Need a better type for json data
    if not exiftool_path:
        return {}

    try:
        version_output = subprocess.run(
            [exiftool_path, "-ver"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        version = _parse_version(version_output)
        if version < EXIFTOOL_MIN_VERSION:
            raise RuntimeError(
                f"ExifTool version {version_output} is vulnerable to CVE-2021-22204. "
                "Please upgrade to version {EXIFTOOL_MIN_VERSION[0]}.{EXIFTOOL_MIN_VERSION[1]} or later."
            )
    except OSError as e:
        raise RuntimeError(f"Failed to invoke exiftool at {exiftool_path}: {e}") from e
    except (subprocess.CalledProcessError, ValueError) as e:
        raise RuntimeError("Failed to verify ExifTool version.") from e

    cur_pos = file_stream.tell()
    try:
        output = subprocess.run(
            [exiftool_path, "-json", "-"],
            input=file_stream.read(),
            capture_output=True,
            text=False,
        ).stdout

        return json.loads(
            output.decode(
                "utf-8"
            ),  # ExifTool always outputs UTF-8 encoded JSON, even if the input file is not UTF-8 encoded
        )[0]
    except OSError as e:
        raise RuntimeError(f"Failed to invoke exiftool at {exiftool_path}: {e}") from e
    finally:
        file_stream.seek(cur_pos)
