import json
import subprocess
import sys
from typing import Any, Union
from urllib.error import URLError
from urllib.parse import urlparse

def _parse_version(version_output: str) -> tuple[int, int]:
    version_parts = version_output.split(" ")
    major_version = int(version_parts[0].split(".")[0])
    minor_version = int(version_parts[0].split(".")[1])
    return major_version, minor_version

def _get_exiftool_path() -> Union[str, None]:
    exiftool_path = shutil.which("exiftool")
    if not exiftool_path:
        print("ExifTool not found in PATH. Please install it or provide the path explicitly.")
        sys.exit(1)
    return exiftool_path

def _check_exiftool_version(exiftool_path: str) -> None:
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

def exiftool_metadata(
    file_stream: BinaryIO,
    *,
    exiftool_path: Union[str, None] = None,
) -> dict:
    exiftool_path = exiftool_path or _get_exiftool_path()
    _check_exiftool_version(exiftool_path)

    cur_pos = file_stream.tell()
    try:
        output = subprocess.run(
            [exiftool_path, "-json", "-"],
            input=file_stream.read(),
            capture_output=True,
            text=False,
        ).stdout

        return json.loads(
            output.decode("utf-8"),
            object_hook=lambda d: [d] if d else None,
        )[0]
    except (OSError, URLError) as e:
        raise RuntimeError(f"Failed to invoke exiftool at {exiftool_path}: {e}") from e
    finally:
        file_stream.seek(cur_pos)
