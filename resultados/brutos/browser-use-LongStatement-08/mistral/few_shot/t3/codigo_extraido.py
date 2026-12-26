def _start_own_chromium(why: str, setup: RuntimeError | None) -> str:
    from browser_use.auth import browser_use_api_key
    from browser_use.browser import local
    from browser_use.mcp.cli_mcp import _install_chromium, no_browser_text

    def _remove_udd(udd):
        try:
            shutil.rmtree(udd, ignore_errors=True)
        except Exception:
            pass

    def _start_chromium():
        chromium = local.LocalBrowser()
        try:
            ws = chromium.start(user_data_dir=_own_chromium_dir())
        except RuntimeError as e:
            if not str(e).startswith('No Chrome, Chromium or Edge found') or local.has_display():
                raise
            _install_chromium()
            return chromium.start(user_data_dir=_own_chromium_dir())
        return ws

    def _start_own_chromium_inner():
        udd = _own_chromium_dir()
        _remove_udd(udd)
        chromium = _start_chromium()
        installed = ''

        try:
            chromium = _start_chromium()
        except Exception as e:
            chromium.stop()
            if setup is not None:
                raise setup from None
            try:
                browser_use_api_key()
                cloud = ', or start a cloud browser: start_remote_daemon()'
            except RuntimeError:
                cloud = ', or for a Browser Use Cloud browser: browser-use login, then start_remote_daemon()'
            raise RuntimeError(no_browser_text(f"no Chrome to attach ({why}), and browser-use's own Chromium", e, cloud)) from None

        print(
            f"browser-use: Browser: browser-use's own Chromium on a temp profile, not your Chrome ({why}). Later calls "
            f'use it too; `browser-use --reload` closes it.{installed}',
            file=sys.stderr,
        )
        return chromium

    return _start_own_chromium_inner()
