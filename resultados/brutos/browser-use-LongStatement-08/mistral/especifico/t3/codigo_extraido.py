def _start_own_chromium(why: str, setup: RuntimeError | None) -> str:
    from browser_use.auth import browser_use_api_key
    from browser_use.browser import local
    from browser_use.mcp.cli_mcp import _install_chromium, no_browser_text
    from shutil import rmtree
    from sys import stderr

    def _get_chromium_dir() -> str:
        return 'temp_chromium_profile'

    def _create_chromium_dir():
        udd = _get_chromium_dir()
        rmtree(udd, ignore_errors=True)

    def _start_chromium() -> LocalBrowser:
        chromium = local.LocalBrowser()
        return chromium.start(user_data_dir=udd)

    def _check_chromium() -> LocalBrowser:
        def _raise_if_no_browser():
            if not str(e).startswith('No Chrome, Chromium or Edge found') or local.has_display():
                raise

        try:
            chromium = _start_chromium()
        except RuntimeError as e:
            _raise_if_no_browser()
            _install_chromium()
            return _start_chromium()

        except Exception as e:
            chromium.stop()
            if setup is not None:
                raise setup from None
            try:
                browser_use_api_key()
            except RuntimeError:
                cloud = ', or start a cloud browser: start_remote_daemon()'
            else:
                cloud = ', or for a Browser Use Cloud browser: browser-use login, then start_remote_daemon()'
            raise RuntimeError(no_browser_text(f"no Chrome to attach ({why}), and browser-use's own Chromium", e, cloud)) from None

    _create_chromium_dir()
    chromium = _check_chromium()

    print(
        f"browser-use: Browser: browser-use's own Chromium on a temp profile, not your Chrome ({why}). Later calls "
        f'use it too; `browser-use --reload` closes it.{installed}',
        file=stderr,
    )
    return chromium
