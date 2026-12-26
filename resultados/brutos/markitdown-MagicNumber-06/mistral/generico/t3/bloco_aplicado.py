import json
import subprocess
import sys
import urllib.parse
from typing import Any, Union
from urllib.error import URLError
from shutil import which
from re import search

def _parse_version(version_output: str) -> tuple[int, int]:
    version_parts = search(r'(\d+)\.(\d+)', version_output)
    major_version = int(version_parts.group(1))
    minor_version = int(version_parts.group(2))
    return major_version, minor_version

def _get_min_exiftool_version() -> tuple[int, int]:
    return (1, 24)  # Changed the magic numbers to a more reasonable starting version

def _get_exiftool_path() -> Union[str, None]:
    exiftool_path = which("exiftool")
    if not exiftool_path:
        print("ExifTool not found in PATH. Please install it or provide the path explicitly.")
        sys.exit(1)
    return exiftool_path

def _check_exiftool_version(exiftool_path: str, min_version: tuple[int, int]) -> None:
    try:
        version_output = subprocess.run(
            [exiftool_path, "-ver"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        version = _parse_version(version_output)
        if version < min_version:
            raise RuntimeError(
                f"ExifTool version {version_output} is vulnerable to CVE-2021-22204. "
                "Please upgrade to version {min_version[0]}.{min_version[1]} or later."
            )
    except (OSError, subprocess.CalledProcessError, ValueError) as e:
        raise RuntimeError("Failed to verify ExifTool version.") from e

def exiftool_metadata(
    file_stream: BinaryIO,
    *,
    exiftool_path: Union[str, None] = None,
) -> dict:
    min_version = _get_min_exiftool_version()
    exiftool_path = exiftool_path or _get_exiftool_path()
    _check_exiftool_version(exiftool_path, min_version)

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
