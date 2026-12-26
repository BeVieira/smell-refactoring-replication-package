def _install_browser_use_tool() -> None:
	uv = shutil.which('uv')
	if not uv:
		raise RuntimeError('Installing the Browser Use skill requires `uv`. Install uv, then rerun `browser-use skill install`.')

	version = get_browser_use_version()
	if version == 'unknown':
		raise RuntimeError('Cannot tell which browser-use version is running; rerun without --install-cli.')

	if is_browser_use_installed():
		return

	python = f'{sys.version_info[0]}.{sys.version_info[1]}'
	args = ['tool', 'install', '--python', python, '--upgrade', '--force', f'browser-use=={version}']
	result = subprocess.run([uv, *args])
	if result.returncode != 0:
		raise RuntimeError(f'Failed to install browser-use with `uv {" ".join(args)}`.')

def is_browser_use_installed() -> bool:
	probe = subprocess.run([uv, 'tool', 'dir'], capture_output=True, text=True)
	tool_dir = probe.stdout.strip()
	if probe.returncode != 0 or not tool_dir:
		return False
	return Path(sys.prefix).resolve() != (Path(tool_dir) / 'browser-use').resolve()
