def _start_own_chromium(why: str, setup: Optional[RuntimeError]) -> str:
    own_chromium_dir = _own_chromium_dir()
    shutil.rmtree(own_chromium_dir, ignore_errors=True)

    chromium = local.LocalBrowser()
    ws = None

    def start_chromium():
        try:
            ws = chromium.start(user_data_dir=own_chromium_dir)
        except RuntimeError as e:
            if not str(e).startswith('No Chrome, Chromium or Edge found') or local.has_display():
                raise

            _install_chromium()
            ws = chromium.start(user_data_dir=own_chromium_dir)

    def handle_exception(e):
        chromium.stop()
        if setup is not None:
            raise setup from None

        try:
            browser_use_api_key()
        except RuntimeError:
            cloud = ", or start a cloud browser: start_remote_daemon()"
        else:
            cloud = ", or for a Browser Use Cloud browser: browser-use login, then start_remote_daemon()"
        raise RuntimeError(no_browser_text(f"no Chrome to attach ({why}), and browser-use's own Chromium", e, cloud)) from None

    def print_message():
        print(
            f"browser-use: Browser: browser-use's own Chromium on a temp profile, not your Chrome ({why}). Later calls "
            f'use it too; `browser-use --reload` closes it.{" Installed Playwright's Chromium first (%.0f s)." % (_install_chromium().total_seconds()) if ws else ""}',
            file=sys.stderr,
        )

    try:
        start_chromium()
    except Exception as e:
        handle_exception(e)

    print_message()
    return ws
