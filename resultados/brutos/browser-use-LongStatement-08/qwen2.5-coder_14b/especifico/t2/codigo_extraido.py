def _start_own_chromium(why: str, setup: RuntimeError | None) -> str:
    """Launch the CLI's own Chromium (headless with no display) on a fresh profile, detached: it outlives this call.
    As --cli-mcp: Playwright's Chromium is installed first only on a machine with no browser and no display."""
    from browser_use.auth import browser_use_api_key
    from browser_use.browser import local
    from browser_use.mcp.cli_mcp import _install_chromium, no_browser_text

    udd, installed, chromium = _own_chromium_dir(), '', local.LocalBrowser()
    shutil.rmtree(udd, ignore_errors=True)
    try:
        try:
            ws = chromium.start(user_data_dir=udd)
        except RuntimeError as e:
            if not str(e).startswith('No Chrome, Chromium or Edge found') or local.has_display():
                raise
            installed = f" Installed Playwright's Chromium first ({_install_chromium():.0f} s)."
            ws = chromium.start(user_data_dir=udd)
    except Exception as e:
        chromium.stop()  # one that did not open its DevTools port in time is still running
        if setup is not None:  # a browser find_binary cannot launch (Brave, Arc): the setup steps are the way
            raise setup from None
        cloud = _get_cloud_browser_instructions()
        raise RuntimeError(no_browser_text(f"no Chrome to attach ({why}), and browser-use's own Chromium", e, cloud)) from None
    _print_browser_use_message(why, installed)
    return ws

def _get_cloud_browser_instructions() -> str:
    try:
        browser_use_api_key()
        return ', or start a cloud browser: start_remote_daemon()'
    except RuntimeError:  # MissingAPIKeyError, or a corrupt key store
        return ', or for a Browser Use Cloud browser: browser-use login, then start_remote_daemon()'

def _print_browser_use_message(why: str, installed: str) -> None:
    message = (
        f"browser-use: Browser: browser-use's own Chromium on a temp profile, not your Chrome ({why}). "
        f"Later calls use it too; `browser-use --reload` closes it.{installed}"
    )
    print(message, file=sys.stderr)
