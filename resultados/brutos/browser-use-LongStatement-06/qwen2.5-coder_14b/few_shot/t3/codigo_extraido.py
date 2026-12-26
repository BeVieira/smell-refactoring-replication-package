def find_binary(executable_path: str | None = None, *, chrome_only: bool = False) -> str:
    """executable_path, then BH_CHROME_PATH / CHROME_PATH (browser-harness's names), then the platform's Chrome,
    Chromium and Edge. chrome_only: Google Chrome only (a copied Chrome profile's cookies decrypt only in Chrome)."""
    if executable_path:
        if not Path(executable_path).expanduser().is_file():
            raise FileNotFoundError(f'executable_path={executable_path!r} is not a file')
        if is_snap(str(Path(executable_path).expanduser())):
            raise RuntimeError(_snap_error(executable_path))
        return str(Path(executable_path).expanduser())

    tried = [p for k in ('BH_CHROME_PATH', 'CHROME_PATH') if (p := (os.environ.get(k) or '').strip())]
    for path in tried:  # it silently fell back to another browser
        if not Path(path).expanduser().is_file():
            logger.warning('BH_CHROME_PATH / CHROME_PATH %r is not a file; looking for an installed browser instead', path)

    on_path: list[str] = []
    if sys.platform == 'darwin':
        apps = ['Google Chrome'] if chrome_only else ['Google Chrome', 'Chromium', 'Microsoft Edge', 'Google Chrome Canary']
        tried += _get_macos_paths(apps)
    elif sys.platform == 'win32':
        rels = [r'Google\Chrome\Application\chrome.exe']
        rels += [] if chrome_only else [r'Chromium\Application\chrome.exe', r'Microsoft\Edge\Application\msedge.exe']
        roots = [r for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') if (r := os.environ.get(k))]
        tried += _get_windows_paths(rels, roots)
    else:
        on_path = ['google-chrome-stable', 'google-chrome']
        on_path += [] if chrome_only else ['chromium', 'chromium-browser', 'microsoft-edge-stable', 'microsoft-edge']
        tried += _get_unix_paths(on_path)

    if not chrome_only:
        tried += playwright_chromium()  # `browser-use install` (Playwright's Chromium), last: an installed Chrome wins

    snaps = []
    for path in tried:
        if Path(path).expanduser().is_file():
            if is_snap(str(Path(path).expanduser())):
                snaps.append(path)
                continue
            return str(Path(path).expanduser())

    if snaps:
        raise RuntimeError(_snap_error(snaps[0]))

    tried += [f'{n} on PATH' for n in on_path]

    if chrome_only:  # a copied Chrome profile needs real Chrome: Playwright's Chromium cannot decrypt its cookies
        raise RuntimeError(
            f'No Google Chrome found (tried {", ".join(tried)}). Install it, or pass executable_path=... or set BH_CHROME_PATH.'
        )

    raise RuntimeError(
        f'No Chrome, Chromium or Edge found (tried {", ".join(tried)}). Install one or run `browser-use install` '
        "(Playwright's Chromium), or pass executable_path=... or set BH_CHROME_PATH."
    )

def _get_macos_paths(apps):
    paths = []
    for a in apps:
        for root in (Path('/Applications'), Path.home() / 'Applications'):
            path = str(root / f'{a}.app/Contents/MacOS/{a}')
            paths.append(path)
    return paths

def _get_windows_paths(rels, roots):
    paths = []
    for rel in rels:
        for root in roots:
            path = str(Path(root) / rel)
            paths.append(path)
    return paths

def _get_unix_paths(on_path):
    paths = []
    for n in on_path:
        if (p := shutil.which(n)):  # a bare name would be a file in the working directory
            paths.append(p)
    return paths
