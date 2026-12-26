def _install_browser_use_tool() -> None:
    _check_uv()

    from browser_use.utils import get_browser_use_version

    version = get_browser_use_version()
    if version == 'unknown':
        raise RuntimeError('Cannot tell which browser-use version is running; rerun without --install-cli.')

    tool_dir = _get_tool_dir()
    if tool_dir:
        current_tool_path = Path(sys.prefix).resolve() / 'browser-use'
        if current_tool_path.resolve() == tool_dir:
            print(f'browser-use {version} is already installed as a uv tool (this one); not reinstalling it.')
            return

    _install_browser_use(version)

def _check_uv() -> None:
    uv = shutil.which('uv')
    if not uv:
        raise RuntimeError('Installing the Browser Use skill requires `uv`. Install uv, then rerun `browser-use skill install`.')

def _get_tool_dir() -> str:
    probe = subprocess.run([uv, 'tool', 'dir'], capture_output=True, text=True)
    return probe.stdout.strip() if probe.returncode == 0 else None

def _install_browser_use(version: str) -> None:
    python = f'{sys.version_info[0]}.{sys.version_info[1]}'
    args = ['tool', 'install', '--python', python, '--upgrade', '--force', f'browser-use=={version}']
    result = subprocess.run([uv, *args])
    if result.returncode != 0:
        raise RuntimeError(f'Failed to install browser-use with `uv {" ".join(args)}`.')
