def _install_browser_use_tool() -> None:
	uv = shutil.which('uv')
	if not uv:
		raise RuntimeError('Installing the Browser Use skill requires `uv`. Install uv, then rerun `browser-use skill install`.')

	version = get_browser_use_version()
	if version == 'unknown':
		raise RuntimeError('Cannot tell which browser-use version is running; rerun without --install-cli.')

	tool_dir = _get_tool_dir()
	if not tool_dir:
		raise RuntimeError('Cannot determine uv tool directory.')

	if Path(sys.prefix).resolve() == (Path(tool_dir) / 'browser-use').resolve():
		print(f'browser-use {version} is already installed as a uv tool (this one); not reinstalling it.')
		return

	install_args = ['tool', 'install', '--python', f'{sys.version_info[0]}.{sys.version_info[1]}', '--upgrade', '--force', f'browser-use=={version}']

	try:
		subprocess.run([uv, *install_args], check=True)
	except subprocess.CalledProcessError as e:
		raise RuntimeError(f'Failed to install browser-use with `uv {" ".join(install_args)}`.') from e

def _get_tool_dir() -> str:
	try:
		probe = subprocess.run([uv, 'tool', 'dir'], capture_output=True, text=True)
		if probe.returncode != 0 or not probe.stdout.strip():
			raise ValueError('Unexpected tool directory output.')
		return probe.stdout.strip()
	except subprocess.CalledProcessError:
		raise RuntimeError('Failed to determine uv tool directory.') from e
