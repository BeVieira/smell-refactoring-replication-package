import subprocess
import json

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
        min_version = (12, 24)
        if version < min_version:
            raise RuntimeError(
                f"ExifTool version {version_output} is vulnerable to CVE-2021-22204. "
                "Please upgrade to version 12.24 or later."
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
