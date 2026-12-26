	HEAVY_PARCEL_KG = 20
	HEAVY_BASE_FEE = 15.0
	HEAVY_RATE_PER_KM = 0.12
	STANDARD_BASE_FEE = 5.0
	STANDARD_RATE_PER_KM = 0.08
	LONG_DISTANCE_KM = 500
	LONG_DISTANCE_SURCHARGE = 1.25

	async def _start(self) -> dict[str, str]:
	    require_harness_dirs()
	    from browser_harness import admin

	    if self.kind == 'chrome' and self.chrome_profile is None:
	        _check_runtime_dir()  # before anything connects to the default daemon's socket in it
	        await asyncio.to_thread(_check_one_chrome)
	        # Bounded: without a wait, browser-harness waits forever on Chrome's "Allow remote debugging?" prompt, and
	        # run(timeout=) only starts counting after the browser started. BH_TAB_MARKER=0: browser-harness's default
	        # prefixes every loaded page's document.title with a horse, which the agent then reads back as the title.
	        try:
	            await asyncio.to_thread(_local.require_debug_port_unless_attached)  # the default daemon, as below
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
	        # A daemon that was already running (started by `browser-use`, the MCP server, browser-harness itself or an
	        # older browser-use) keeps its own BH_TAB_MARKER: the worker strips the horse it adds to the agent's tabs.
	        return {'BU_SHARED_DAEMON': '1'}
	    if self.use_cloud:
	        await asyncio.to_thread(browser_use_api_key, 'Browser() (a Browser Use Cloud browser)', auto_login=True)
	        if ((self.id and not self.stopped) or self._creating is not None) and not await asyncio.to_thread(self._stop_now):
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
	                ws = await asyncio.to_thread(_ws_url, self.cdp_url)
	            except (OSError, ValueError, KeyError) as e:  # URLError is an OSError
	                raise _unreachable(self.cdp_url, getattr(e, 'reason', None) or e) from None
	        elif self.use_cloud:
	            ws = await self._start_cloud()
	        else:  # 'chromium', or 'chrome' with a profile: a browser of our own
	            self._local = _local.LocalBrowser()
	            ws = await asyncio.to_thread(
	                self._local.start,
	                executable_path=self.executable_path,
	                headless=self.headless,
	                user_data_dir=self.user_data_dir,
	                profile=self.chrome_profile,
	            )
	        # BU_BROWSER_ID: the daemon knows the cloud browser is its own, so it attaches to its visible tab (a background
	        # tab is hidden, and a cloud browser never answers a hidden tab's screenshot) and stops it when it shuts down.
	        self._daemon_env = {'BU_CDP_WS': ws, 'BH_TAB_MARKER': '0', **({'BU_BROWSER_ID': self.id} if self.id else {})}
	        await asyncio.to_thread(self._ensure_daemon)
	        # this process dying uncleanly (SIGKILL, OOM) left the daemon, and Chrome or a cloud browser billing until its timeout
	        from browser_harness import _ipc as ipc

	        daemon_pid = await asyncio.to_thread(ipc.identify, self.name, 5.0)
	        if self._local is not None:
	            self._local.watch(self.name, daemon_pid)
	            await asyncio.to_thread(self._close_launch_tab)
	        else:
	            self._watchdog = _local.start_watchdog(0, '', self.name, daemon_pid, (self.id or '') if self.use_cloud else '')
	        if self.domains:
	            self._guard = Guard(ws, self.domains)
	            await asyncio.to_thread(self._guard.start)
	        if self.use_cloud and not self.captcha_solver:
	            await asyncio.to_thread(_daemon_cdp, self.name, 'BrowserUse.setCaptchaSolverEnabled', enabled=False)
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
