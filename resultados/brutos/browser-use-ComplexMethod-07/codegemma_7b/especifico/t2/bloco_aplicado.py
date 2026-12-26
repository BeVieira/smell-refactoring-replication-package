	async def _start(self) -> dict[str, str]:
	    require_harness_dirs()
	    from browser_harness import admin

	    if self.kind == 'chrome' and self.chrome_profile is None:
	        _check_runtime_dir()
	        await asyncio.to_thread(_check_one_chrome)
	        await self._handle_chrome_debugging()
	        return {'BU_SHARED_DAEMON': '1'}

	    if self.use_cloud:
	        await self._handle_cloud_browser()

	    _install_cleanup()
	    _name_daemon_files()
	    self.name = f'bu{uuid.uuid4().hex[:8]}'
	    _validate_browser_name()

	    _LIVE.add(self)
	    await self._start_browser()

	    if self.use_cloud and not self.captcha_solver:
	        await asyncio.to_thread(_daemon_cdp, self.name, 'BrowserUse.setCaptchaSolverEnabled', enabled=False)

	    if self.live_view is not False and self.live_url:
	        self._print_live_view_url()

	    env = {'BU_NAME': self.name, 'BU_OWN_BROWSER': '1', **({'BU_REMOTE_BROWSER': '1'} if self.use_cloud else {})}

	    if self.use_cloud and not self.captcha_solver:
	        env['BU_CAPTCHA_SOLVER'] = 'off'

	    return env

	async def _handle_chrome_debugging(self):
	    try:
	        await asyncio.to_thread(_local.require_debug_port_unless_attached)
	        await asyncio.to_thread(admin.ensure_daemon, wait=LOCAL_START_WAIT_S, env={'BH_TAB_MARKER': '0'})
	    except RuntimeError as e:
	        self._handle_chrome_debugging_error(e)

	def _handle_chrome_debugging_error(self, e):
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

	async def _handle_cloud_browser(self):
	    await asyncio.to_thread(browser_use_api_key, 'Browser() (a Browser Use Cloud browser)', auto_login=True)
	    if ((self.id and not self.stopped) or self._creating is not None) and not await asyncio.to_thread(self._stop_now):
	        raise RuntimeError(
	            f'Cloud browser {self.id or "(still being created)"} is still running and could not be stopped; retry '
	            'browser.stop()'
	        )

	async def _start_browser(self):
	    if self.cdp_url:
	        ws = await asyncio.to_thread(_ws_url, self.cdp_url)
	    elif self.use_cloud:
	        ws = await self._start_cloud()
	    else:
	        self._local = _local.LocalBrowser()
	        ws = await asyncio.to_thread(
	            self._local.start,
	            executable_path=self.executable_path,
	            headless=self.headless,
	            user_data_dir=self.user_data_dir,
	            profile=self.chrome_profile,
	        )

	    self._daemon_env = {'BU_CDP_WS': ws, 'BH_TAB_MARKER': '0', **({'BU_BROWSER_ID': self.id} if self.id else {})}
	    await asyncio.to_thread(self._ensure_daemon)

	    daemon_pid = await asyncio.to_thread(ipc.identify, self.name, 5.0)
	    if self._local is not None:
	        self._local.watch(self.name, daemon_pid)
	        await asyncio.to_thread(self._close_launch_tab)
	    else:
	        self._watchdog = _local.start_watchdog(0, '', self.name, daemon_pid, (self.id or '') if self.use_cloud else '')

	    if self.domains:
	        self._guard = Guard(ws, self.domains)
	        await asyncio.to_thread(self._guard.start)

	def _validate_browser_name(self):
	    if self.name is None:
	        raise RuntimeError('Browser name cannot be None.')

	def _print_live_view_url(self):
	    with contextlib.suppress(OSError, ValueError):
	        print(f'Live view: {self.live_url}', file=sys.stderr)
	        record_auth_event('live_view_printed')

	    if self.live_view:
	        with contextlib.suppress(Exception):
	            webbrowser.open(self.live_url, new=2)
