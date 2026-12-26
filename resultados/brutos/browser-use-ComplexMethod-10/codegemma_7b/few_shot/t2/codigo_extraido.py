def _install_browser_use_tool() -> None:
	try:
		uv = shutil.which('uv')
		if not uv:
			raise RuntimeError('Installing the Browser Use skill requires `uv`. Install uv, then rerun `browser-use skill install`.')

		version = get_browser_use_version()
		if version == 'unknown':
			raise RuntimeError('Cannot tell which browser-use version is running; rerun without --install-cli.')

		tool_dir = subprocess.check_output([uv, 'tool', 'dir'], text=True).strip()
		if not tool_dir:
			raise RuntimeError('Cannot tell where uv keeps its tools (`uv tool dir` failed); rerun without --install-cli.')

		if Path(sys.prefix).resolve() == (Path(tool_dir) / 'browser-use').resolve():
			print(f'browser-use {version} is already installed as a uv tool (this one); not reinstalling it.')
			return

		python = f'{sys.version_info[0]}.{sys.version_info[1]}'
		result = subprocess.run([uv, 'tool', 'install', '--python', python, '--upgrade', '--force', f'browser-use=={version}'], check=True)
	except Exception as e:
		raise RuntimeError(f'Failed to install browser-use tool: {e}') from e
