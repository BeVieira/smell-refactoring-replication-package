def _install_browser_use_tool() -> None:
    uv = _check_uv_installed()
    version = _get_browser_use_version()
    _validate_version(version)
    tool_dir = _get_tool_directory(uv)
    _validate_tool_directory(tool_dir)
    if _is_browser_use_already_installed(tool_dir, version):
        print(f'browser-use {version} is already installed as a uv tool (this one); not reinstalling it.')
        return
    python_version = f'{sys.version_info[0]}.{sys.version_info[1]}'
    _install_browser_use_with_uv(uv, python_version, version)


def _check_uv_installed() -> str:
    uv = shutil.which('uv')
    if not uv:
        raise RuntimeError('Installing the Browser Use skill requires `uv`. Install uv, then rerun `browser-use skill install`. ')
    return uv


def _get_browser_use_version() -> str:
    from browser_use.utils import get_browser_use_version
    version = get_browser_use_version()
    return version


def _validate_version(version: str) -> None:
    if version == 'unknown':
        raise RuntimeError('Cannot tell which browser-use version is running; rerun without --install-cli.')


def _get_tool_directory(uv: str) -> str:
    probe = subprocess.run([uv, 'tool', 'dir'], capture_output=True, text=True)
    tool_dir = probe.stdout.strip()
    return tool_dir


def _validate_tool_directory(tool_dir: str) -> None:
    if not tool_dir:
        raise RuntimeError('Cannot tell where uv keeps its tools (`uv tool dir` failed); rerun without --install-cli.')


def _is_browser_use_already_installed(tool_dir: str, version: str) -> bool:
    return Path(sys.prefix).resolve() == (Path(tool_dir) / 'browser-use').resolve()


def _install_browser_use_with_uv(uv: str, python_version: str, version: str) -> None:
    args = ['tool', 'install', '--python', python_version, '--upgrade', '--force', f'browser-use=={version}']
    result = subprocess.run([uv, *args])
    if result.returncode != 0:
        raise RuntimeError(f'Failed to install browser-use with `uv {" ".join(args)}`.')
