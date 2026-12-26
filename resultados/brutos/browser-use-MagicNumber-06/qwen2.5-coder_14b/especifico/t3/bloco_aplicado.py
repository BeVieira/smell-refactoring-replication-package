def require_debug_port() -> None:
    """Before a browser-harness daemon discovers your Chrome: one of your browsers must have remote debugging on. With
    none, browser-harness 0.1.13 attached to whatever answered on 127.0.0.1:9222 / 9223, which any local user or
    process can open (another user's Chrome, a fake one): the agent then typed your secrets into their browser.
    A Chrome that is closed is launched as browser-harness does; else chrome://inspect opens and this raises."""
    from browser_harness import admin, daemon

    if not admin._is_local_chrome_mode():
        return
    # browser-harness reads every dir's DevToolsActivePort in turn and attaches to whatever answers on its port, or
    # falls through to 9222 / 9223 when that is not a browser: a left-over file whose port someone now holds is both.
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
    if not has_display():  # a server or container: no Chrome window to turn remote debugging on in
        raise RuntimeError(
            'remote-debugging-setup: no browser here has remote debugging on, and there is no display to turn it on in '
            'Chrome. Set BU_CDP_URL to http://127.0.0.1:PORT of a Chrome started with --remote-debugging-port=PORT, or '
            'use a cloud browser (start_remote_daemon() in the CLI, Browser() in the library).'
        )
    if not daemon.supported_browser_running() and admin._launch_browser():
        DEFAULT_TIMEOUT = 3
        deadline = time.monotonic() + (daemon.TOGGLE_BOOT_GRACE if daemon.remote_debugging_toggle_profiles() else DEFAULT_TIMEOUT)
        while time.monotonic() < deadline:
            if live_debug_dirs():
                return
            time.sleep(0.3)
    admin._open_chrome_inspect_once()
    raise RuntimeError(
        'remote-debugging-setup: none of your browsers has remote debugging on (no live DevToolsActivePort in '
        f'{", ".join(map(str, daemon.PROFILES))}). In Chrome, open chrome://inspect/#remote-debugging, tick "Allow remote '
        'debugging for this browser instance", then run again and click Allow. Ports 9222/9223 are never guessed: for '
        'a Chrome you started with --remote-debugging-port=PORT, set BU_CDP_URL to http://127.0.0.1:PORT or pass '
        'Browser(cdp_url=...).'
    )

def _left_over(base) -> bool:
    # Placeholder for the actual implementation of _left_over
    pass
