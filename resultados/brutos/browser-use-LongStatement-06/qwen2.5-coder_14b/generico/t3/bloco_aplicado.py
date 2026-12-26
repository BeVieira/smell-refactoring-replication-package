import os
import sys
import shutil
from pathlib import Path
from typing import Optional

def is_snap(path: str) -> bool:
    # Placeholder for the actual implementation
    pass

def _snap_error(path: str) -> str:
    # Placeholder for the actual implementation
    pass

def playwright_chromium() -> list[str]:
    # Placeholder for the actual implementation
    pass

def find_binary(executable_path: Optional[str] = None, *, chrome_only: bool = False) -> str:
    """Find the binary path for the browser executable. Searches in the given order:
    executable_path, then BH_CHROME_PATH / CHROME_PATH (browser-harness's names), then the platform's Chrome,
    Chromium and Edge. chrome_only: Google Chrome only (a copied Chrome profile's cookies decrypt only in Chrome)."""
    if executable_path:
        path = Path(executable_path).expanduser()
        if not path.is_file():
            raise FileNotFoundError(f'executable_path={executable_path!r} is not a file')
        if is_snap(str(path)):
            raise RuntimeError(_snap_error(executable_path))
        return str(path)

    tried = [Path(os.environ.get(k, '').strip()).expanduser() for k in ('BH_CHROME_PATH', 'CHROME_PATH') if os.environ.get(k)]
    for path in tried:
        if not path.is_file():
            logger.warning('BH_CHROME_PATH / CHROME_PATH %r is not a file; looking for an installed browser instead', path)

    on_path = []
    if sys.platform == 'darwin':
        apps = ['Google Chrome'] if chrome_only else ['Google Chrome', 'Chromium', 'Microsoft Edge', 'Google Chrome Canary']
        tried += [
            str(root / f'{a}.app/Contents/MacOS/{a}')
            for a in apps
            for root in (Path('/Applications'), Path.home() / 'Applications')
        ]
    elif sys.platform == 'win32':
        rels = [r'Google\Chrome\Application\chrome.exe']
        rels += [] if chrome_only else [r'Chromium\Application\chrome.exe', r'Microsoft\Edge\Application\msedge.exe']
        roots = [Path(os.environ.get(k)) for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') if os.environ.get(k)]
        tried += [str(root / rel) for rel in rels for root in roots]
    else:
        on_path = ['google-chrome-stable', 'google-chrome']
        on_path += [] if chrome_only else ['chromium', 'chromium-browser', 'microsoft-edge-stable', 'microsoft-edge']
        tried += [shutil.which(n) for n in on_path]

    if not chrome_only:
        tried += playwright_chromium()

    snaps = []
    for path in tried:
        path = Path(path).expanduser()
        if path.is_file():
            if is_snap(str(path)):
                snaps.append(path)
                continue
            return str(path)

    if snaps:
        raise RuntimeError(_snap_error(snaps[0]))

    tried += [f'{n} on PATH' for n in on_path]
    if chrome_only:
        raise RuntimeError(
            f'No Google Chrome found (tried {", ".join(tried)}). Install it, or pass executable_path=... or set BH_CHROME_PATH.'
        )
    raise RuntimeError(
        f'No Chrome, Chromium or Edge found (tried {", ".join(tried)}). Install one or run `browser-use install` '
        "(Playwright's Chromium), or pass executable_path=... or set BH_CHROME_PATH."
    )
