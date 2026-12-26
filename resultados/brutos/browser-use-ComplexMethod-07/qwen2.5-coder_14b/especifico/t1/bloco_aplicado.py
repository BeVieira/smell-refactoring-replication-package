	async def _start(self) -> dict[str, str]:
	    require_harness_dirs()
	    from browser_harness import admin

	    if self.kind == 'chrome' and self.chrome_profile is None:
	        await self._handle_chrome_start()
	        return {'BU_SHARED_DAEMON': '1'}
	    if self.use_cloud:
	        await self._handle_cloud_start()
	    _install_cleanup()
	    _name_daemon_files()
	    self.name = f'bu{uuid.uuid4().hex[:8]}'
	    try:
	        _check_socket_path(self.name)
	    except RuntimeError:
	        self.name = None
	        raise
	    _LIVE.add(self)
	    ws = await self._get_ws_url()
	    self._daemon_env = self._create_daemon_env(ws)
	    await asyncio.to_thread(self._ensure_daemon)
	    await self._setup_watchdog(ws)
	    await self._setup_guard(ws)
	    await self._handle_captcha_solver()
	    if self.use_cloud:
	        record_auth_event('cloud_browser_started')
	    if self.live_view is not False and self.live_url:
	        self._print_live_view()
	        self._open_live_view()
	    env = self._create_final_env()
	    return env

	async def _handle_chrome_start(self):
	    _check_runtime_dir()
	    await asyncio.to_thread(_check_one_chrome)
	    try:
	        await asyncio.to_thread(_local.require_debug_port_unless_attached)
	        await asyncio.to_thread(admin.ensure_daemon, wait=LOCAL_START_WAIT_S, env={'BH_TAB_MARKER': '0'})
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

	async def _handle_cloud_start(self):
	    await asyncio.to_thread(browser_use_api_key, 'Browser() (a Browser Use Cloud browser)', auto_login=True)
	    if ((self.id and not self.stopped) or self._creating is not None) and not await asyncio.to_thread(self._stop_now):
	        raise RuntimeError(
	            f'Cloud browser {self.id or "(still being created)"} is still running and could not be stopped; retry '
	            'browser.stop()'
	        )

	async def _get_ws_url(self):
	    if self.cdp_url:
	        try:
	            return await asyncio.to_thread(_ws_url, self.cdp_url)
	        except (OSError, ValueError, KeyError) as e:
	            raise _unreachable(self.cdp_url, getattr(e, 'reason', None) or e) from None
	    elif self.use_cloud:
	        return await self._start_cloud()
	    else:
	        self._local = _local.LocalBrowser()
	        return await asyncio.to_thread(
	            self._local.start,
	            executable_path=self.executable_path,
	            headless=self.headless,
	            user_data_dir=self.user_data_dir,
	            profile=self.chrome_profile,
	        )

	def _create_daemon_env(self, ws):
	    return {'BU_CDP_WS': ws, 'BH_TAB_MARKER': '0', **({'BU_BROWSER_ID': self.id} if self.id else {})}

	async def _setup_watchdog(self, ws):
	    from browser_harness import _ipc as ipc

	    daemon_pid = await asyncio.to_thread(ipc.identify, self.name, 5.0)
	    if self._local is not None:
	        self._local.watch(self.name, daemon_pid)
	        await asyncio.to_thread(self._close_launch_tab)
	    else:
	        self._watchdog = _local.start_watchdog(0, '', self.name, daemon_pid, (self.id or '') if self.use_cloud else '')

	async def _setup_guard(self, ws):
	    if self.domains:
	        self._guard = Guard(ws, self.domains)
	        await asyncio.to_thread(self._guard.start)

	async def _handle_captcha_solver(self):
	    if self.use_cloud and not self.captcha_solver:
	        await asyncio.to_thread(_daemon_cdp, self.name, 'BrowserUse.setCaptchaSolverEnabled', enabled=False)

	def _print_live_view(self):
	    with contextlib.suppress(OSError, ValueError):
	        print(f'Live view: {self.live_url}', file=sys.stderr)
	        record_auth_event('live_view_printed')

	def _open_live_view(self):
	    if self.live_view:
	        with contextlib.suppress(Exception):
	            webbrowser.open(self.live_url, new=2)

	def _create_final_env(self):
	    env = {'BU_NAME': self.name, 'BU_OWN_BROWSER': '1', **({'BU_REMOTE_BROWSER': '1'} if self.use_cloud else {})}
	    if self.use_cloud and not self.captcha_solver:
	        env['BU_CAPTCHA_SOLVER'] = 'off'
	    return env
