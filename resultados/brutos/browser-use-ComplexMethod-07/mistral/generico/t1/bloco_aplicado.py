	from typing import Dict, Optional
	import asyncio
	import uuid
	import sys
	from contextlib import suppress
	import browser_harness
	from browser_harness import _ipc as ipc
	from browser_harness.local import LocalBrowser
	from browser_harness.admin import ensure_daemon
	from browser_use_api_key import browser_use_api_key
	from _ws_url import _ws_url
	from _unreachable import _unreachable
	from _local import _local, LocalBrowser as LocalBrowserBase
	from _daemon_cdp import _daemon_cdp
	from guard import Guard

	class LocalBrowser(LocalBrowserBase):
	    def watch(self, name: str, daemon_pid: int):
	        super().watch(name, daemon_pid)
	        asyncio.create_task(self._close_launch_tab())

	async def _start(browser: browser_harness.Browser) -> Dict[str, str]:
	    require_harness_dirs()

	    if browser.kind == 'chrome' and browser.chrome_profile is None:
	        _check_runtime_dir()
	        await asyncio.create_task(_check_one_chrome)
	        await asyncio.create_task(_local.require_debug_port_unless_attached)
	        await asyncio.create_task(ensure_daemon(wait=LOCAL_START_WAIT_S, env={'BH_TAB_MARKER': '0'}))

	        if not await asyncio.create_task(browser._stop_now):
	            raise RuntimeError(
	                f'Browser("chrome") could not attach to your Chrome: ...'
	            )

	    if browser.use_cloud:
	        await asyncio.create_task(browser_use_api_key('Browser() (a Browser Use Cloud browser)', auto_login=True))

	        if (
	            (browser.id and not browser.stopped)
	            or browser._creating is not None
	        ) and not await asyncio.create_task(browser._stop_now):
	            raise RuntimeError(
	                f'Cloud browser {browser.id or "(still being created)"} is still running and could not be stopped; retry browser.stop()'
	            )

	    _install_cleanup()
	    _name_daemon_files()
	    browser.name = f'bu{uuid.uuid4().hex[:8]}'

	    try:
	        _check_socket_path(browser.name)
	    except RuntimeError:
	        browser.name = None
	        raise

	    _LIVE.add(browser)

	    browser._daemon_env = {
	        'BU_CDP_WS': None,
	        'BH_TAB_MARKER': '0',
	        **({'BU_BROWSER_ID': browser.id} if browser.id else {})
	    }

	    if browser.cdp_url:
	        try:
	            browser._daemon_env['BU_CDP_WS'] = await asyncio.create_task(_ws_url(browser.cdp_url))
	        except (OSError, ValueError, KeyError) as e:
	            raise _unreachable(browser.cdp_url, getattr(e, 'reason', None) or e)

	    if browser.use_cloud:
	        browser._daemon_env['BU_CDP_WS'] = await browser._start_cloud()
	    else:
	        browser._local = LocalBrowser()
	        browser._daemon_env['BU_CDP_WS'] = await asyncio.create_task(browser._local.start(**{
	            'executable_path': browser.executable_path,
	            'headless': browser.headless,
	            'user_data_dir': browser.user_data_dir,
	            'profile': browser.chrome_profile,
	        }))

	    await asyncio.create_task(browser._ensure_daemon)

	    daemon_pid = await asyncio.create_task(ipc.identify(browser.name, 5.0))

	    if browser._local is not None:
	        browser._local.watch(browser.name, daemon_pid)
	    else:
	        browser._watchdog = LocalBrowser.start_watchdog(0, '', browser.name, daemon_pid, (browser.id or '') if browser.use_cloud else '')

	    if browser.domains:
	        browser._guard = Guard(browser._daemon_env['BU_CDP_WS'], browser.domains)
	        await asyncio.create_task(browser._guard.start)

	    if browser.use_cloud and not browser.captcha_solver:
	        await asyncio.create_task(_daemon_cdp(browser.name, 'BrowserUse.setCaptchaSolverEnabled', enabled=False))

	    if browser.use_cloud:
	        record_auth_event('cloud_browser_started')

	    if browser.live_view is not False and browser.live_url:
	        with suppress(OSError, ValueError):
	            print(f'Live view: {browser.live_url}', file=sys.stderr)
	            record_auth_event('live_view_printed')

	        if browser.live_view:
	            with suppress(Exception):
	                webbrowser.open(browser.live_url, new=2)

	    env = {
	        'BU_NAME': browser.name,
	        'BU_OWN_BROWSER': '1',
	        **({'BU_REMOTE_BROWSER': '1'} if browser.use_cloud else {})
	    }

	    if browser.use_cloud and not browser.captcha_solver:
	        env['BU_CAPTCHA_SOLVER'] = 'off'

	    return env
