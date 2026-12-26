def _get_tool_dir() -> Path:
    def _run_probe(command):
        return _run_uv_command('tool', command)

    uv = shutil.which('uv')
    if not uv:
        raise RuntimeError('Installing the Browser Use skill requires `uv`. Install uv, then rerun `browser-use skill install`.')

    probe = _run_probe('dir')
    return Path(probe.stdout.strip())

def _run_uv_command(command, *args, capture_output=True, text=True) -> subprocess.CompletedProcess:
    return subprocess.run([f'{sys.prefix}/bin/uv', command] + list(args), capture_output=capture_output, text=text)

def _run_uv_command_and_check(command, *args, capture_output=True, text=True) -> None:
    result = _run_uv_command(command, *args, capture_output=capture_output, text=text)
    if result.returncode != 0 or not result.stdout.strip():
        raise RuntimeError(f'Cannot tell where uv keeps its tools (`uv {command} {args}` failed); rerun without --install-cli.')

def _install_browser_use_tool() -> None:
    _run_uv_command_and_check('tool', 'dir')

    tool_dir = _get_tool_dir()
    if Path(sys.prefix).resolve() == (Path(tool_dir) / 'browser-use').resolve():
        print(f'browser-use is already installed as a uv tool (this one); not reinstalling it.')
        return

    python = f'{sys.version_info[0]}.{sys.version_info[1]}'
    _run_uv_command('tool', 'install', '--python', python, '--upgrade', '--force', 'browser-use==unknown')
