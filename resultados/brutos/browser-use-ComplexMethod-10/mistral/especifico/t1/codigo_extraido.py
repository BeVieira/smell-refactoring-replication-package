def _get_uv_path():
    return shutil.which('uv')

def _get_browser_use_version():
    from browser_use.utils import get_browser_use_version
    return get_browser_use_version()

def _get_uv_tool_dir():
    uv_path = _get_uv_path()
    probe = subprocess.run([uv_path, 'tool', 'dir'], capture_output=True, text=True)
    return probe.stdout.strip() if probe.returncode == 0 else None

def _is_browser_use_installed_as_uv_tool():
    tool_dir = _get_uv_tool_dir()
    return Path(sys.prefix).resolve() == (Path(tool_dir) / 'browser-use').resolve() if tool_dir else False

def _install_browser_use_tool():
    uv_path = _get_uv_path()
    if not uv_path:
        raise RuntimeError('Installing the Browser Use skill requires `uv`. Install uv, then rerun `browser-use skill install`.')

    version = _get_browser_use_version()
    if version == 'unknown':
        raise RuntimeError('Cannot tell which browser-use version is running; rerun without --install-cli.')

    if _is_browser_use_installed_as_uv_tool():
        print(f'browser-use {version} is already installed as a uv tool (this one); not reinstalling it.')
        return

    python = f'{sys.version_info[0]}.{sys.version_info[1]}'
    args = ['tool', 'install', '--python', python, '--upgrade', '--force', f'browser-use=={version}']
    result = subprocess.run([uv_path, *args])
    if result.returncode != 0:
        raise RuntimeError(f'Failed to install browser-use with `uv {" ".join(args)}`.')
