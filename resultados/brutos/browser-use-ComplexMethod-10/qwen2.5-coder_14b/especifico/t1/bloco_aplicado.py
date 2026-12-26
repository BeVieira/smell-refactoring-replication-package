def _install_browser_use_tool() -> None:
    uv = _check_uv_installed()
    version = _get_browser_use_version()
    tool_dir = _get_tool_directory(uv)
    _check_tool_directory(tool_dir)
    _check_browser_use_installed(tool_dir, version)
    _install_browser_use(uv, version)

def _check_uv_installed() -> str:
    uv = shutil.which('uv')
    if not uv:
        raise RuntimeError('Installing the Browser Use skill requires `uv`. Install uv, then rerun `browser-use skill install`.')
    return uv

def _get_browser_use_version() -> str:
    from browser_use.utils import get_browser_use_version
    version = get_browser_use_version()
    if version == 'unknown':
        raise RuntimeError('Cannot tell which browser-use version is running; rerun without --install-cli.')
    return version

def _get_tool_directory(uv: str) -> str:
    probe = subprocess.run([uv, 'tool', 'dir'], capture_output=True, text=True)
    tool_dir = probe.stdout.strip()
    if probe.returncode != 0 or not tool_dir:
        raise RuntimeError('Cannot tell where uv keeps its tools (`uv tool dir` failed); rerun without --install-cli.')
    return tool_dir

def _check_tool_directory(tool_dir: str, version: str) -> None:
    if Path(sys.prefix).resolve() == (Path(tool_dir) / 'browser-use').resolve():
        print(f'browser-use {version} is already installed as a uv tool (this one); not reinstalling it.')
        sys.exit(0)

def _install_browser_use(uv: str, version: str) -> None:
    python = f'{sys.version_info[0]}.{sys.version_info[1]}'
    args = ['tool', 'install', '--python', python, '--upgrade', '--force', f'browser-use=={version}']
    result = subprocess.run([uv, *args])
    if result.returncode != 0:
        raise RuntimeError(f'Failed to install browser-use with `uv {" ".join(args)}`.')
