	async def _start(self) -> dict[str, str]:
	    require_harness_dirs()
	    from browser_harness import admin

	    if self.kind == 'chrome' and self.chrome_profile is None:
	        await self._setup_chrome()
	        return {'BU_SHARED_DAEMON': '1'}
	    if self.use_cloud:
	        await self._setup_cloud_browser()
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
	    await self._start_daemon(ws)
	    await self._handle_domains(ws)
	    await self._handle_cloud_settings()
	    await self._handle_live_view()
	    env = await self._prepare_environment()
	    return env

	async def _handle_domains(self, ws):
	    if self.domains:
	        self._guard = Guard(ws, self.domains)
	        await asyncio.to_thread(self._guard.start)

	async def _handle_cloud_settings(self):
	    if self.use_cloud and not self.captcha_solver:
	        await asyncio.to_thread(_daemon_cdp, self.name, 'BrowserUse.setCaptchaSolverEnabled', enabled=False)
	    if self.use_cloud:
	        record_auth_event('cloud_browser_started')

	async def _handle_live_view(self):
	    if self.live_view is not False and self.live_url:
	        with contextlib.suppress(OSError, ValueError):
	            print(f'Live view: {self.live_url}', file=sys.stderr)
	            record_auth_event('live_view_printed')
	        if self.live_view:
	            with contextlib.suppress(Exception):
	                webbrowser.open(self.live_url, new=2)

	async def _prepare_environment(self) -> dict[str, str]:
	    env = {'BU_NAME': self.name, 'BU_OWN_BROWSER': '1', **({'BU_REMOTE_BROWSER': '1'} if self.use_cloud else {})}
	    if self.use_cloud and not self.captcha_solver:
	        env['BU_CAPTCHA_SOLVER'] = 'off'
	    return env
