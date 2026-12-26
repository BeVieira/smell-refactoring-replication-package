from browser_harness import admin, daemon

def require_debug_port() -> None:
    """Checks if remote debugging is enabled and raises an error if not."""
    if not admin._is_local_chrome_mode():
        return

    for base in daemon.PROFILES:
        if daemon._devtools_port_live(base) and _left_over(base):
            raise RuntimeError(
                'remote-debugging-setup: left-over DevToolsActivePort detected. Please delete it and run again.'
            )

    if live_debug_dirs():
        return

    if not has_display():
        raise RuntimeError(
            'remote-debugging-setup: no browser has remote debugging on and no display is available.'
        )

    if not daemon.supported_browser_running() and admin._launch_browser():
        deadline = time.monotonic() + (daemon.TOGGLE_BOOT_GRACE if daemon.remote_debugging_toggle_profiles() else 3)
        while time.monotonic() < deadline:
            if live_debug_dirs():
                return
            time.sleep(0.3)

    admin._open_chrome_inspect_once()

    raise RuntimeError(
        'remote-debugging-setup: no browser has remote debugging on. Please enable it in Chrome and run again.'
    )
