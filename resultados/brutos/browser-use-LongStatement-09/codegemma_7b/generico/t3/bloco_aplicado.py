import shutil
import subprocess
from pathlib import Path
import sys

def _install_browser_use_tool() -> None:
    uv = shutil.which('uv')
    if not uv:
        raise RuntimeError('Installing the Browser Use skill requires `uv`. Install uv, then rerun `browser-use skill install`.')

    from browser_use.utils import get_browser_use_version

    version = get_browser_use_version()
    if version == 'unknown':
        raise RuntimeError('Cannot tell which browser-use version is running; rerun without --install-cli.')

    tool_dir = _get_uv_tool_dir()
    if not tool_dir:
        raise RuntimeError('Cannot determine uv tool directory.')

    if Path(sys.prefix).resolve() == (Path(tool_dir) / 'browser-use').resolve():
        print(f'browser-use {version} is already installed as a uv tool (this one); not reinstalling it.')
        return

    install_browser_use(version, uv)

def _get_uv_tool_dir() -> str:
    probe = subprocess.run([uv, 'tool', 'dir'], capture_output=True, text=True)
    if probe.returncode != 0 or not probe.stdout.strip():
        return None
    return probe.stdout.strip()

def install_browser_use(version: str, uv: str) -> None:
    python = f'{sys.version_info[0]}.{sys.version_info[1]}'
    args = ['tool', 'install', '--python', python, '--upgrade', '--force', f'browser-use=={version}']
    try:
        subprocess.run([uv, *args], check=True)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f'Failed to install browser-use with `uv {" ".join(args)}`.') from e
