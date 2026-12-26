from pathlib import Path
import os
import shutil
from typing import List
import logging

def find_binary(executable_path: str | None = None, chrome_only: bool = False) -> str:
    def _get_env_paths(env_vars: List[str], prefix: str) -> List[str]:
        paths = []
        for env_var in env_vars:
            path = os.environ.get(env_var) or ''
            path = path.strip()
            if path:
                paths.append(path)
        return [prefix + path for path in paths]

    def _is_snap(path: str) -> bool:
        # Implement snap detection logic here
        pass

    def _snap_error(path: str) -> str:
        # Implement snap error message logic here
        pass

    def _get_platform_apps(chrome_only: bool) -> List[str]:
        if sys.platform == 'darwin':
            apps = ['Google Chrome'] if chrome_only else ['Google Chrome', 'Chromium', 'Microsoft Edge', 'Google Chrome Canary']
            return [str(root / f'{a}.app/Contents/MacOS/{a}') for a in apps for root in (Path('/Applications'), Path.home() / 'Applications')]
        elif sys.platform == 'win32':
            rels = [r'Google\Chrome\Application\chrome.exe']
            rels += [] if chrome_only else [r'Chromium\Application\chrome.exe', r'Microsoft\Edge\Application\msedge.exe']
            roots = [r for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') if (r := os.environ.get(k))]
            return [str(Path(root) / rel) for rel in rels for root in roots]
        else:
            return ['google-chrome-stable', 'google-chrome'] + ([] if chrome_only else ['chromium', 'chromium-browser', 'microsoft-edge-stable', 'microsoft-edge'])

    def _get_on_path_apps(on_path: List[str]) -> List[str]:
        return [p for n in on_path if (p := shutil.which(n))]

    def _get_tried_paths(chrome_only: bool) -> List[str]:
        tried = _get_env_paths(['BH_CHROME_PATH', 'CHROME_PATH'], '')
        tried += _get_platform_apps(chrome_only)
        return _get_on_path_apps(tried)

    def _check_and_raise_errors(snaps: List[str]):
        if snaps:
            raise RuntimeError(_snap_error(snaps[0]))

    if executable_path:
        if not Path(executable_path).expanduser().is_file():
            raise FileNotFoundError(f'executable_path={executable_path!r} is not a file')
        if is_snap(str(Path(executable_path).expanduser())):
            raise RuntimeError(_snap_error(executable_path))
        return str(Path(executable_path).expanduser())

    tried = _get_tried_paths(chrome_only)
    snaps = []
    for path in tried:
        if Path(path).expanduser().is_file():
            if is_snap(str(Path(path).expanduser())):
                snaps.append(path)
                continue
            return str(Path(path).expanduser())
    _check_and_raise_errors(snaps)
    if chrome_only:
        raise RuntimeError(
            f'No Google Chrome found (tried {", ".join(tried)}). Install it, or pass executable_path=... or set BH_CHROME_PATH.'
        )
    raise RuntimeError(
        f'No Chrome, Chromium or Edge found (tried {", ".join(tried)}). Install one or run `browser-use install` '
        " (Playwright's Chromium), or pass executable_path=... or set BH_CHROME_PATH."
    )
