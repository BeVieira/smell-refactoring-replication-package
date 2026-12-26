def _install_browser_use_tool() -> None:
    uv = shutil.which('uv')
    if not uv:
        raise RuntimeError('Installing the Browser Use skill requires `uv`. Install uv, then rerun `browser-use skill install`.')

    version = get_browser_use_version()
    if version == 'unknown':
        raise RuntimeError('Cannot tell which browser-use version is running; rerun without --install-cli.')

    if is_browser_use_installed(version):
        print(f'browser-use {version} is already installed as a uv tool (this one); not reinstalling it.')
        return

    install_browser_use(version, uv)

def is_browser_use_installed(version: str) -> bool:
    tool_dir = get_tool_dir()
    return (Path(sys.prefix).resolve() == (Path(tool_dir) / 'browser-use').resolve()
            and subprocess.run([uv, 'tool', 'list', f'browser-use=={version}'], capture_output=True, text=True).returncode == 0)

def install_browser_use(version: str, uv: str) -> None:
    python = f'{sys.version_info[0]}.{sys.version_info[1]}'
    args = ['tool', 'install', '--python', python, '--upgrade', '--force', f'browser-use=={version}']
    result = subprocess.run([uv, *args])
    if result.returncode != 0:
        raise RuntimeError(f'Failed to install browser-use with `uv {" ".join(args)}`.')

def get_tool_dir():
    probe = subprocess.run([uv, 'tool', 'dir'], capture_output=True, text=True)
    if probe.returncode != 0 or not probe.stdout.strip():
        raise RuntimeError('Cannot tell where uv keeps its tools (`uv tool dir` failed); rerun without --install-cli.')
    return probe.stdout.strip()
