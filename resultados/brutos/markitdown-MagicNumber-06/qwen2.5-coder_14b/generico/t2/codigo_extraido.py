import json
import subprocess
from typing import Any, BinaryIO, Union

def _parse_version(version_str: str) -> tuple:
    return tuple(map(int, version_str.split('.')))

def exiftool_metadata(
    file_stream: BinaryIO,
    *,
    exiftool_path: Union[str, None],
) -> Any:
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
        min_version = (12, 24)
        if version < min_version:
            raise RuntimeError(
                f"ExifTool version {version_output} is vulnerable to CVE-2021-22204. "
                "Please upgrade to version 12.24 or later."
            )
    except (OSError, subprocess.CalledProcessError, ValueError) as e:
        raise RuntimeError("Failed to verify ExifTool version.") from e

    cur_pos = file_stream.tell()
    try:
        output = subprocess.run(
            [exiftool_path, "-json", "-"],
            input=file_stream.read(),
            capture_output=True,
            text=False,
        ).stdout

        return json.loads(output.decode("utf-8"))[0]
    except OSError as e:
        raise RuntimeError(f"Failed to invoke exiftool at {exiftool_path}: {e}") from e
    finally:
        file_stream.seek(cur_pos)
