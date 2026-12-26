import shutil
import subprocess
import sys
from pathlib import Path
from browser_use.utils import get_browser_use_version

def _install_browser_use_tool() -> None:
    uv_path = shutil.which('uv')
    if not uv_path:
        raise RuntimeError('Installing the Browser Use skill requires `uv`. Install uv, then rerun `browser-use skill install`.')

    version = get_browser_use_version()
    if version == 'unknown':
        raise RuntimeError('Cannot tell which browser-use version is running; rerun without --install-cli.')

    tool_dir = _get_tool_directory(uv_path)
    if Path(sys.prefix).resolve() == (Path(tool_dir) / 'browser-use').resolve():
        print(f'browser-use {version} is already installed as a uv tool (this one); not reinstalling it.')
        return

    python_version = f'{sys.version_info[0]}.{sys.version_info[1]}'
    install_args = _create_install_args(version, python_version)
    _run_uv_command(uv_path, install_args)

def _get_tool_directory(uv_path: str) -> str:
    probe = subprocess.run([uv_path, 'tool', 'dir'], capture_output=True, text=True)
    tool_dir = probe.stdout.strip()
    if probe.returncode != 0 or not tool_dir:
        raise RuntimeError('Cannot tell where uv keeps its tools (`uv tool dir` failed); rerun without --install-cli.')
    return tool_dir

def _create_install_args(version: str, python_version: str) -> list:
    return ['tool', 'install', '--python', python_version, '--upgrade', '--force', f'browser-use=={version}']

def _run_uv_command(uv_path: str, args: list) -> None:
    result = subprocess.run([uv_path, *args])
    if result.returncode != 0:
        raise RuntimeError(f'Failed to install browser-use with `uv {" ".join(args)}`.')
