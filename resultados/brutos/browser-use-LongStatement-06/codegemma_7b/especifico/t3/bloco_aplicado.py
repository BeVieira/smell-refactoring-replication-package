def find_binary(executable_path: str | None = None, *, chrome_only: bool = False) -> str:
	"""executable_path, then BH_CHROME_PATH / CHROME_PATH (browser-harness's names), then the platform's Chrome,
	Chromium and Edge. chrome_only: Google Chrome only (a copied Chrome profile's cookies decrypt only in Chrome)."""

	if executable_path:
		return _validate_path(executable_path)

	paths = _find_paths(chrome_only)

	for path in paths:
		if Path(path).expanduser().is_file():
			return str(Path(path).expanduser())

	raise RuntimeError(_snap_error(paths[0] if paths else None))

def _validate_path(path: str) -> str:
	if not Path(path).expanduser().is_file():
		raise FileNotFoundError(f'executable_path={path!r} is not a file')
	if is_snap(str(Path(path).expanduser())):
		raise RuntimeError(_snap_error(path))
	return str(Path(path).expanduser())

def _find_paths(chrome_only: bool) -> list[str]:
	paths = _find_paths_common(chrome_only)

	if sys.platform == 'darwin':
		paths += _find_paths_darwin(chrome_only)
	elif sys.platform == 'win32':
		paths += _find_paths_win32(chrome_only)
	else:
		paths += _find_paths_linux(chrome_only)

	paths += _find_paths_playwright()  # New helper function

	return paths

def _find_paths_common(chrome_only: bool) -> list[str]:
	paths = [p for k in ('BH_CHROME_PATH', 'CHROME_PATH') if (p := (os.environ.get(k) or '').strip())]
	return paths

def _find_paths_darwin(chrome_only: bool) -> list[str]:
	apps = ['Google Chrome'] if chrome_only else ['Google Chrome', 'Chromium', 'Microsoft Edge', 'Google Chrome Canary']
	return [
		str(root / f'{a}.app/Contents/MacOS/{a}')
		for a in apps
		for root in (Path('/Applications'), Path.home() / 'Applications')
	]

def _find_paths_win32(chrome_only: bool) -> list[str]:
	rels = [r'Google\Chrome\Application\chrome.exe']
	rels += [] if chrome_only else [r'Chromium\Application\chrome.exe', r'Microsoft\Edge\Application\msedge.exe']
	roots = [r for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') if (r := os.environ.get(k))]
	return [str(Path(root) / rel) for rel in rels for root in roots]

def _find_paths_linux(chrome_only: bool) -> list[str]:
	return [p for n in ('google-chrome-stable', 'google-chrome') if (p := shutil.which(n))]  # a bare name would be a file in the working directory

def _find_paths_playwright() -> list[str]:
	return [playwright_chromium()]  # `browser-use install` (Playwright's Chromium), last: an installed Chrome wins
