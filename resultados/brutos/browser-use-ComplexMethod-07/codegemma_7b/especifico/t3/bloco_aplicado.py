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
