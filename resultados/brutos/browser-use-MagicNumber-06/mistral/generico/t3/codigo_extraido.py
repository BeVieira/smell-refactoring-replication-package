from browser_harness import admin, daemon
from pathlib import Path
import time

def _is_local_chrome_mode():
    return callable(admin._is_local_chrome_mode)

def _devtools_port_live(base):
    return callable(_devtools_port_live_impl)(base)

def _left_over(base):
    return (base / 'DevToolsActivePort').is_file()

def _devtools_port_live_impl(base):
    def wrapper(base):
        return daemon._devtools_port_live(base)
    return wrapper

def live_debug_dirs():
    for base in daemon.PROFILES:
        if _devtools_port_live(base) and _left_over(base):
            return True
    return False

def has_display():
    # a server or container: no Chrome window to turn remote debugging on in
    return False

def supported_browser_running():
    return callable(daemon.supported_browser_running)

def _launch_browser():
    return callable(admin._launch_browser)

def _open_chrome_inspect_once():
    return callable(admin._open_chrome_inspect_once)

def require_debug_port():
    if not _is_local_chrome_mode():
        return

    for base in daemon.PROFILES:
        if _devtools_port_live(base) and _left_over(base):
            port = (base / 'DevToolsActivePort').read_text(errors='replace').split()[0]
            raise RuntimeError(
                f'remote-debugging-setup: {base / "DevToolsActivePort"} is left from an earlier browser session and '
                f'another process now listens on its port {port}; browser-harness would attach to that process. Delete '
                'that file (Chrome writes a new one when remote debugging starts), then run again.'
            )

    if live_debug_dirs():
        return

    if not has_display():
        raise RuntimeError(
            'remote-debugging-setup: no browser here has remote debugging on, and there is no display to turn it on in '
            'Chrome. Set BU_CDP_URL to http://127.0.0.1:PORT of a Chrome started with --remote-debugging-port=PORT, or '
            'use a cloud browser (start_remote_daemon() in the CLI, Browser() in the library).'
        )

    if not supported_browser_running() and _launch_browser():
        deadline = time.monotonic() + (daemon.TOGGLE_BOOT_GRACE if daemon.remote_debugging_toggle_profiles() else 3)
        while time.monotonic() < deadline:
            if live_debug_dirs():
                return
            time.sleep(0.3)

    _open_chrome_inspect_once()
    raise RuntimeError(
        'remote-debugging-setup: none of your browsers has remote debugging on (no live DevToolsActivePort in '
        f'{", ".join(map(str, daemon.PROFILES))}). In Chrome, open chrome://inspect/#remote-debugging, tick "Allow remote '
        'debugging for this browser instance", then run again and click Allow. Ports 9222/9223 are never guessed: for '
        'a Chrome you started with --remote-debugging-port=PORT, set BU_CDP_URL to http://127.0.0.1:PORT or pass '
        'Browser(cdp_url=...).'
    )
