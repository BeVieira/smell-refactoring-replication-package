def find_binary(executable_path: str | None = None, chrome_only: bool = False) -> str:
    def _get_paths(apps, platform):
        roots = [r for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') if (r := os.environ.get(k))]
        return [str(Path(root) / rel) for rel in apps for root in roots]

    def _get_on_path():
        on_path = ['google-chrome-stable', 'google-chrome']
        on_path += [] if chrome_only else ['chromium', 'chromium-browser', 'microsoft-edge-stable', 'microsoft-edge']
        return on_path

    def _split_long_lines(lines):
        lines_list = lines.split('\n')
        for i, line in enumerate(lines_list):
            if len(line) > 120:
                lines_list[i] = line[:80] + '\n' + line[80:]
        return '\n'.join(lines_list)

    def _find_binary_on_path():
        on_path = _get_on_path()
        return [p for n in on_path if (p := shutil.which(n))]

    def _find_binary_in_paths(apps, platform):
        paths = _get_paths(apps, platform)
        return [p for p in paths if Path(p).expanduser().is_file()]

    def _find_binary_in_env():
        apps = ['BH_CHROME_PATH', 'CHROME_PATH']
        return [(k, (os.environ.get(k) or '').strip()) for k in apps if (p := (os.environ.get(k) or '').strip())]

    def _find_binary_in_snap():
        def is_snap(path):
            return any(snap in path for snap in SNAP_SOURCES)

        SNAP_SOURCES = [
            'snap',
            'snapd.socket',
            'snapd.socket.d',
            'snapd.apparmor.d',
            'snapd.apparmor.d.swappiness',
            'snapd.apparmor.d.tmp',
            'snapd.apparmor.d.tmp.mnt',
            'snapd.apparmor.d.tmp.mnt.db',
            'snapd.apparmor.d.tmp.mnt.db.snap',
            'snapd.apparmor.d.tmp.mnt.db.snap.snapd',
            'snapd.apparmor.d.tmp.mnt.db.snap.snapd.apparmor',
            'snapd.apparmor.d.tmp.mnt.db.snap.snapd.apparmor.d',
            'snapd.apparmor.d.tmp.mnt.db.snap.snapd.apparmor.d.tmp',
            'snapd.apparmor.d.tmp.mnt.db.snap.snapd.apparmor.d.tmp.mnt',
            'snapd.apparmor.d.tmp.mnt.db.snap.snapd.apparmor.d.tmp.mnt.db',
            'snapd.apparmor.d.tmp.mnt.db.snap.snapd.apparmor.d.tmp.mnt.db.snap',
            'snapd.apparmor.d.tmp.mnt.db.snap.snapd.apparmor.d.tmp.mnt.db.snap.snapd',
            'snapd.apparmor.d.tmp.mnt.db.snap.snapd.apparmor.d.tmp.mnt.db.snap.snapd.apparmor',
        ]

        return [p for p in _find_binary_in_paths([], sys.platform) if is_snap(str(Path(p).expanduser()))]

    def _find_binary_in_playwright():
        if not chrome_only:
            return ['chromium']
        return []

    tried = []
    if executable_path:
        if not Path(executable_path).expanduser().is_file():
            raise FileNotFoundError(f'executable_path={executable_path!r} is not a file')
        if is_snap(str(Path(executable_path).expanduser())):
            raise RuntimeError(_snap_error(executable_path))
        return str(Path(executable_path).expanduser())

    tried += [p for k, p in _find_binary_in_env() if Path(p).expanduser().is_file()]

    if sys.platform == 'darwin':
        apps = ['Google Chrome'] if chrome_only else ['Google Chrome', 'Chromium', 'Microsoft Edge', 'Google Chrome Canary']
        tried += _find_binary_in_paths(apps, sys.platform)
    elif sys.platform == 'win32':
        rels = [r'Google\Chrome\Application\chrome.exe']
        rels += [] if chrome_only else [r'Chromium\Application\chrome.exe', r'Microsoft\Edge\Application\msedge.exe']
        tried += _find_binary_in_paths(rels, sys.platform)
    else:
        on_path = _find_binary_on_path()
        tried += _split_long_lines(_find_binary_on_path())

    tried += _find_binary_in_playwright()

    snaps = []
    for path in tried:
        if Path(path).expanduser().is_file():
            if is_snap(str(Path(path).expanduser())):
                snaps.append(path)
                continue
            return str(Path(path).expanduser())
    if snaps:
        raise RuntimeError(_snap_error(snaps[0]))

    tried += [f'{n} on PATH' for n in _split_long_lines(_find_binary_on_path())]
    if chrome_only:
        raise RuntimeError(
            f'No Google Chrome found (tried {", ".join(tried)}). Install it, or pass executable_path=... or set BH_CHROME_PATH.'
        )
    raise RuntimeError(
        f'No Chrome, Chromium or Edge found (tried {", ".join(tried)}). Install one or run `browser-use install` '
        " (Playwright's Chromium), or pass executable_path=... or set BH_CHROME_PATH."
    )
