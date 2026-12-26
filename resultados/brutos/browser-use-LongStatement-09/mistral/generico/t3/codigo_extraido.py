import os
import pathlib
import shutil
import subprocess
import sys

def _get_uv_path() -> pathlib.Path:
    uv = shutil.which('uv')
    if not uv:
        raise RuntimeError('Installing the Browser Use skill requires `uv`. Install uv, then rerun `browser-use skill install`.')
    return pathlib.Path(uv).resolve()

def _get_browser_use_version() -> str:
    from browser_use.utils import get_browser_use_version
    version = get_browser_use_version()
    if version == 'unknown':
        raise RuntimeError('Cannot tell which browser-use version is running; rerun without --install-cli.')
    return version

def _get_browser_use_installation_path(uv_path: pathlib.Path) -> pathlib.Path:
    probe = subprocess.run([uv, 'tool', 'dir'], capture_output=True, text=True)
    tool_dir = probe.stdout.strip()
    if probe.returncode != 0 or not tool_dir:
        raise RuntimeError('Cannot tell where uv keeps its tools (`uv tool dir` failed); rerun without --install-cli.')
    return pathlib.Path(tool_dir) / 'browser-use'

def _install_browser_use_tool(uv_path: pathlib.Path, version: str) -> None:
    python = f'{sys.version_info[0]}.{sys.version_info[1]}'
    args = ['tool', 'install', '--python', python, '--upgrade', '--force', f'browser-use=={version}']
    result = subprocess.run([uv, *args], cwd=uv_path.resolve())
    if result.returncode != 0:
        raise RuntimeError(f'Failed to install browser-use with `uv {" ".join(args)}`.')

def _is_browser_use_installed(installation_path: pathlib.Path) -> bool:
    return installation_path.resolve() == (Path(sys.prefix).resolve() if sys.platform != 'win32' else pathlib.Path(sys.executable).parent)

def _install_browser_use_tool() -> None:
    uv_path = _get_uv_path()
    version = _get_browser_use_version()
    installation_path = _get_browser_use_installation_path(uv_path)
    if not _is_browser_use_installed(installation_path):
        _install_browser_use_tool(uv_path, version)
