DEBUG_PORT_GRACE_SECONDS = 3
TOGGLE_BOOT_GRACE = 5

DEVTOOLS_PORT_FILE = 'DevToolsActivePort'
PROFILES = daemon.PROFILES

def _left_over(base):
    return (base / DEVTOOLS_PORT_FILE).is_file()

def live_debug_dirs():
    for base in PROFILES:
        if daemon._devtools_port_live(base) and _left_over(base):
            return True
    return False

def has_display():
    # a server or container: no Chrome window to turn remote debugging on in
    return False

def supported_browser_running():
    # ... (assuming the original implementation is correct)
    pass

def _open_chrome_inspect_once():
    # ... (assuming the original implementation is correct)
    pass
