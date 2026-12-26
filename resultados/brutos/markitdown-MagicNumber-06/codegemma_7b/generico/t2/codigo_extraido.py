import subprocess
import json

MAGIC_EXIFTOOL_VERSION = (12, 24)

def exiftool_metadata(
    file_stream: BinaryIO,
    *,
    exiftool_path: Union[str, None],
) -> dict:
    """
    Extracts metadata from a file using ExifTool.

    Args:
        file_stream: A binary stream containing the file data.
        exiftool_path: The path to the ExifTool executable.

    Returns:
        A dictionary containing the extracted metadata.
    """

    if not exiftool_path:
        return {}

    # Verify ExifTool version
    try:
        version_output = subprocess.run(
            [exiftool_path, "-ver"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        version = _parse_version(version_output)
        if version < MAGIC_EXIFTOOL_VERSION:
            raise RuntimeError(
                f"ExifTool version {version_output} is vulnerable to CVE-2021-22204. "
                "Please upgrade to version {MAGIC_EXIFTOOL_VERSION[0]}.{MAGIC_EXIFTOOL_VERSION[1]} or later."
            )
    except Exception as e:
        raise RuntimeError(f"Failed to verify ExifTool version: {e}")

    # Run ExifTool
    cur_pos = file_stream.tell()
    try:
        output = subprocess.run(
            [exiftool_path, "-json", "-"],
            input=file_stream.read(),
            capture_output=True,
            text=False,
        ).stdout

        return json.loads(output.decode("utf-8"))[0]
    except Exception as e:
        raise RuntimeError(f"Failed to extract metadata: {e}")
    finally:
        file_stream.seek(cur_pos)
