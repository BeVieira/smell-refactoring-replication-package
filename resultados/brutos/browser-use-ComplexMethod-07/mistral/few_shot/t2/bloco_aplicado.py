	from concurrent.futures import ThreadPoolExecutor
	from typing import Dict
	import sys
	from browser_harness import admin, _ipc, _local, guard
	from urllib.error import URLError

	class LocalBrowser:
	    def __init__(self):
	        self._watchdog = None

	    def start(self, executable_path, headless, user_data_dir, profile):
	        return asyncio.run(_local.start(executable_path, headless, user_data_dir, profile))

	    def watch(self, name, daemon_pid):
	        self._watchdog = _local.start_watchdog(0, '', name, daemon_pid, '')
	        asyncio.run(_close_launch_tab(name))

	    def close(self):
	        if self._watchdog:
	            self._watchdog.shutdown(wait=False)

	async def _start(self) -> Dict[str, str]:
	    require_harness_dirs()
	    from browser_harness import admin

	    executor = ThreadPoolExecutor()

	    if self.kind == 'chrome' and self.chrome_profile is None:
	        _check_runtime_dir()
	        _check_one_chrome = executor.submit(_check_one_chrome)
	        await asyncio.wait([_local.require_debug_port_unless_attached.run_in_executor(executor, wait=LOCAL_START_WAIT_S),
	                             admin.ensure_daemon.run_in_executor(executor, wait=LOCAL_START_WAIT_S, env={'BH_TAB_MARKER': '0'})])
	        try:
	            await _local.require_debug_port_unless_attached.run_in_executor(executor)
	        except RuntimeError as e:
	            if not str(e).startswith('permission-blocked'):
	                raise RuntimeError(
	                    f"Browser('chrome') could not attach to your Chrome: {e}\nBrowser('chromium') starts a fresh browser "
	                    'that needs no setup.'
	                ) from None
	            raise RuntimeError(
	                f"Browser('chrome'): Chrome did not allow remote debugging within {LOCAL_START_WAIT_S:g}s. Click "
	                'Allow on its "Allow remote debugging?" prompt (macOS: or run `browser-use mac-approve` in another '
	                f'shell), then run again. Detail: {e}'
	            ) from None
	        _local.LocalBrowser().close()

	    if self.use_cloud:
	        executor.submit(browser_use_api_key, 'Browser() (a Browser Use Cloud browser)', auto_login=True)
	        if ((self.id and not self.stopped) or self._creating is not None) and not executor.submit(self._stop_now).result():
	            raise RuntimeError(
	                f'Cloud browser {self.id or "(still being created)"} is still running and could not be stopped; retry '
	                'browser.stop()'
	            )
	    _install_cleanup()
	    _name_daemon_files()
	    self.name = f'bu{uuid.uuid4().hex[:8]}'
	    try:
	        _check_socket_path(self.name)  # before a cloud browser is created and billed
	    except RuntimeError:
	        self.name = None
	        raise
	    _LIVE.add(self)
	    try:
	        if self.cdp_url:
	            try:
	                ws = await asyncio.run(_ws_url(self.cdp_url))
	            except (OSError, ValueError, KeyError) as e:
	                raise _unreachable(self.cdp_url, getattr(e, 'reason', None) or e) from None
	        elif self.use_cloud:
	            ws = await self._start_cloud()
	        else:  # 'chromium', or 'chrome' with a profile: a browser of our own
	            _local_browser = LocalBrowser()
	            ws = await asyncio.run(_local_browser.start(executable_path=self.executable_path,
	                                                         headless=self.headless,
	                                                         user_data_dir=self.user_data_dir,
	                                                         profile=self.chrome_profile))
	        self._daemon_env = {'BU_CDP_WS': ws, 'BH_TAB_MARKER': '0', **({'BU_BROWSER_ID': self.id} if self.id else {})}
	        await asyncio.run(self._ensure_daemon)
	        daemon_pid = await asyncio.run(ipc.identify(self.name, 5.0))
	        if _local_browser:
	            _local_browser.watch(self.name, daemon_pid)
	            await asyncio.run(_close_launch_tab(self.name))
	        else:
	            self._watchdog = _local.start_watchdog(0, '', self.name, daemon_pid, (self.id or '') if self.use_cloud else '')
	        if self.domains:
	            self._guard = guard.Guard(ws, self.domains)
	            await asyncio.run(self._guard.start)
	        if self.use_cloud and not self.captcha_solver:
	            await asyncio.run(_daemon_cdp(self.name, 'BrowserUse.setCaptchaSolverEnabled', enabled=False))
	    except BaseException:
	        await self._stop()
	        raise
	    if self.use_cloud:
	        record_auth_event('cloud_browser_started')
	    if self.live_view is not False and self.live_url:
	        with contextlib.suppress(OSError, ValueError):
	            print(f'Live view: {self.live_url}', file=sys.stderr)
	            record_auth_event('live_view_printed')
	        if self.live_view:
	            with contextlib.suppress(Exception):
	                webbrowser.open(self.live_url, new=2)
	    # BU_OWN_BROWSER: not the user's Chrome, so the agent's tab may be the visible one (repl/worker.py)
	    env = {'BU_NAME': self.name, 'BU_OWN_BROWSER': '1', **({'BU_REMOTE_BROWSER': '1'} if self.use_cloud else {})}
	    if self.use_cloud and not self.captcha_solver:
	        env['BU_CAPTCHA_SOLVER'] = 'off'  # solve_captcha() must not turn it back on (repl/captcha.py)
	    return env
