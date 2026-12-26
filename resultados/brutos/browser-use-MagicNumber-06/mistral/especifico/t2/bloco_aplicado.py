from browser_harness import admin, daemon

DEBUG_PORT = daemon.PORT

def get_debug_port() -> int:
    return DEBUG_PORT

def require_debug_port() -> None:
    if not admin._is_local_chrome_mode():
        return
    for base in daemon.PROFILES:
        if daemon._devtools_port_live(base) and _left_over(base):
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
            'Chrome. Set BU_CDP_URL to http://127.0.0.1:{DEBUG_PORT} of a Chrome started with --remote-debugging-port={DEBUG_PORT}, '
            'or use a cloud browser (start_remote_daemon() in the CLI, Browser() in the library).'
        )
    if not daemon.supported_browser_running() and admin._launch_browser():
        deadline = time.monotonic() + (daemon.TOGGLE_BOOT_GRACE if daemon.remote_debugging_toggle_profiles() else get_debug_port())
        while time.monotonic() < deadline:
            if live_debug_dirs():
                return
            time.sleep(0.3)
    admin._open_chrome_inspect_once()
    raise RuntimeError(
        'remote-debugging-setup: none of your browsers has remote debugging on (no live DevToolsActivePort in '
        f'{", ".join(map(str, daemon.PROFILES))}). In Chrome, open chrome://inspect/#remote-debugging, tick "Allow remote '
        'debugging for this browser instance", then run again and click Allow. Ports {DEBUG_PORT}/{DEBUG_PORT} are never guessed: '
        'for a Chrome you started with --remote-debugging-port={DEBUG_PORT}, set BU_CDP_URL to http://127.0.0.1:{DEBUG_PORT} '
        'or pass Browser(cdp_url=...).'
    )
