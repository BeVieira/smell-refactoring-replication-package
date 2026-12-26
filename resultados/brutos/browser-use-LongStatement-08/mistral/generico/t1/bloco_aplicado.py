import os
import shutil
import sys
from pathlib import Path
from typing import Optional

from browser_use.auth import browser_use_api_key
from browser_use.browser import local
from browser_use.mcp.cli_mcp import _install_chromium, no_browser_text

def _own_chromium_dir() -> Path:
    return Path(local.LOCAL_BROWSERS_DIR) / "own_chromium"

def _start_own_chromium(why: str, setup: Optional[RuntimeError]) -> str:
    udd = _own_chromium_dir()
    shutil.rmtree(udd, ignore_errors=True)

    chromium = local.LocalBrowser()
    try:
        ws = chromium.start(user_data_dir=udd)
    except RuntimeError as e:
        if not str(e).startswith('No Chrome, Chromium or Edge found') or local.has_display():
            raise
        _install_chromium()
        ws = chromium.start(user_data_dir=udd)

    except Exception as e:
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

    print(
        f"browser-use: Browser: browser-use's own Chromium on a temp profile, not your Chrome ({why}). Later calls "
        f'use it too; `browser-use --reload` closes it.{" Installed Playwright's Chromium first (%.0f s)." % (_install_chromium().total_seconds()) if ws else ""}',
        file=sys.stderr,
    )
    return ws
