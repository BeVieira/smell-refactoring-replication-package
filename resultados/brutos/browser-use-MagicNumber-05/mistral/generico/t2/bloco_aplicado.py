	from concurrent.futures import ThreadPoolExecutor
	from typing import Dict
	import sys
	from browser_harness import admin, _ipc, _local, guard
	from urllib.error import URLError

	class LocalBrowser:
	    def __init__(self):
	        self._watchdog = None

	    def start(self, executable_path, headless, user_data_dir, profile):
	        return self._launch(executable_path, headless, user_data_dir, profile)

	    async def watch(self, name, daemon_pid):
	        self._watchdog = _local.start_watchdog(0, '', name, daemon_pid, '')
	        await self._close_launch_tab()

	    def _launch(self, executable_path, headless, user_data_dir, profile):
	        ws = _local.LocalBrowser._launch(executable_path, headless, user_data_dir, profile)
	        self._watchdog = _local.start_watchdog(0, '', user_data_dir, daemon_pid=None, browser_name=profile)
	        return ws

	    async def _close_launch_tab(self):
	        if self._watchdog:
	            await self._watchdog.stop()

	async def _start(browser):
	    require_harness_dirs()
	    from browser_harness import admin

	    if browser.kind == 'chrome' and browser.chrome_profile is None:
	        _check_runtime_dir()
	        with ThreadPoolExecutor() as executor:
	            await executor.submit(_check_one_chrome)

	        await asyncio.to_thread(_local.require_debug_port_unless_attached)
	        await asyncio.to_thread(admin.ensure_daemon, wait=LOCAL_START_WAIT_S, env={'BH_TAB_MARKER': '0'})

	    if browser.use_cloud:
	        with ThreadPoolExecutor() as executor:
	            await executor.submit(browser_use_api_key, 'Browser() (a Browser Use Cloud browser)', auto_login=True)

	        if ((browser.id and not browser.stopped) or browser._creating is not None) and not await asyncio.to_thread(browser._stop_now):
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

	    try:
	        if browser.cdp_url:
	            try:
	                ws = await asyncio.to_thread(_ws_url, browser.cdp_url)
	            except (OSError, ValueError, KeyError) as e:
	                raise _unreachable(browser.cdp_url, getattr(e, 'reason', None) or e) from None
	        elif browser.use_cloud:
	            ws = await browser._start_cloud()
	        else:
	            local_browser = LocalBrowser()
	            ws = await asyncio.to_thread(local_browser.start, executable_path=browser.executable_path, headless=browser.headless, user_data_dir=browser.user_data_dir, profile=browser.chrome_profile)

	        browser._daemon_env = {'BU_CDP_WS': ws, 'BH_TAB_MARKER': '0', **({'BU_BROWSER_ID': browser.id} if browser.id else {})}
	        await asyncio.to_thread(browser._ensure_daemon)

	        daemon_pid = await asyncio.to_thread(_ipc.identify, browser.name, 5.0)
	        if local_browser:
	            local_browser.watch(browser.name, daemon_pid)
	            await local_browser._close_launch_tab()
	        else:
	            browser._watchdog = local_browser.start_watchdog(0, '', browser.name, daemon_pid, (browser.id or '') if browser.use_cloud else '')

	        if browser.domains:
	            browser._guard = guard.Guard(ws, browser.domains)
	            await asyncio.to_thread(browser._guard.start)

	        if browser.use_cloud and not browser.captcha_solver:
	            await asyncio.to_thread(_daemon_cdp, browser.name, 'BrowserUse.setCaptchaSolverEnabled', enabled=False)
	    except BaseException:
	        await browser._stop()
	        raise

	    if browser.use_cloud:
	        record_auth_event('cloud_browser_started')

	    if browser.live_view is not False and browser.live_url:
	        with contextlib.suppress(OSError, ValueError):
	            print(f'Live view: {browser.live_url}', file=sys.stderr)
	            record_auth_event('live_view_printed')

	        if browser.live_view:
	            with contextlib.suppress(Exception):
	                webbrowser.open(browser.live_url, new=2)

	    env = {'BU_NAME': browser.name, 'BU_OWN_BROWSER': '1', **({'BU_REMOTE_BROWSER': '1'} if browser.use_cloud else {})}
	    if browser.use_cloud and not browser.captcha_solver:
	        env['BU_CAPTCHA_SOLVER'] = 'off'  # solve_captcha() must not turn it back on (repl/captcha.py)
	    return env
