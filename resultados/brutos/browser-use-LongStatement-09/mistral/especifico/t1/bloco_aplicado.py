def _install_browser_use_tool() -> None:
    uv = shutil.which('uv')
    if not uv:
        raise RuntimeError('Installing the Browser Use skill requires `uv`. Install uv, then rerun `browser-use skill install`.')

    version = get_browser_use_version()
    if version == 'unknown':
        raise RuntimeError('Cannot tell which browser-use version is running; rerun without --install-cli.')

    probe = _run_uv_command('tool', 'dir')
    tool_dir = probe.stdout.strip()
    if probe.returncode != 0 or not tool_dir:
        raise RuntimeError('Cannot tell where uv keeps its tools (`uv tool dir` failed); rerun without --install-cli.')

    if Path(sys.prefix).resolve() == (Path(tool_dir) / 'browser-use').resolve():
        print(f'browser-use {version} is already installed as a uv tool (this one); not reinstalling it.')
        return

    python = f'{sys.version_info[0]}.{sys.version_info[1]}'
    args = _get_install_args(version, python)
    result = subprocess.run([uv, *args])
    if result.returncode != 0:
        raise RuntimeError(f'Failed to install browser-use with `uv {" ".join(args)}`.')

def _run_uv_command(command, *args, capture_output=True, text=True) -> subprocess.CompletedProcess:
    return subprocess.run([f'{sys.prefix}/bin/uv', command] + list(args), capture_output=capture_output, text=text)

def _get_install_args(version, python) -> list:
    return ['tool', 'install', '--python', python, '--upgrade', '--force', f'browser-use=={version}']
