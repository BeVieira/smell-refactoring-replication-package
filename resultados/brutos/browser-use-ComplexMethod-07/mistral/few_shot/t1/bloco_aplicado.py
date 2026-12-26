	class _StartHelper:
	    def __init__(self, kind, use_cloud, id, stopped, _creating, cdp_url, headless, user_data_dir, chrome_profile, executable_path, domains, live_view, live_url, captcha_solver):
	        self.kind = kind
	        self.use_cloud = use_cloud
	        self.id = id
	        self.stopped = stopped
	        self.creating = _creating
	        self.cdp_url = cdp_url
	        self.headless = headless
	        self.user_data_dir = user_data_dir
	        self.chrome_profile = chrome_profile
	        self.executable_path = executable_path
	        self.domains = domains
	        self.live_view = live_view
	        self.live_url = live_url
	        self.captcha_solver = captcha_solver

	    async def _start(self) -> dict[str, str]:
	        self._check_runtime_dir()
	        if self.kind == 'chrome' and self.chrome_profile is None:
	            await self._check_one_chrome()
	            await self._require_debug_port_unless_attached()
	            self._daemon_env = {'BH_TAB_MARKER': '0'}
	            return {'BU_SHARED_DAEMON': '1'}
	        if self.use_cloud:
	            await self._start_cloud()
	        _install_cleanup()
	        _name_daemon_files()
	        self.name = f'bu{uuid.uuid4().hex[:8]}'
	        _check_socket_path(self.name)
	        _LIVE.add(self)
	        await self._ensure_daemon()
	        if self.cdp_url:
	            await self._ws_url(self.cdp_url)
	        elif self.use_cloud:
	            self._daemon_env = {'BU_CDP_WS': await self._start_cloud(), 'BH_TAB_MARKER': '0'}
	        elif self.kind == 'chromium' or (self.kind == 'chrome' and self._local is not None):
	            self._local = _local.LocalBrowser()
	            await self._local.start(
	                executable_path=self.executable_path,
	                headless=self.headless,
	                user_data_dir=self.user_data_dir,
	                profile=self.chrome_profile,
	            )
	            self._daemon_env = {'BU_CDP_WS': await self._local.cdp_ws(), 'BH_TAB_MARKER': '0', **({'BU_BROWSER_ID': self.id} if self.id else {})}
	        await self._ensure_daemon()
	        if self.domains:
	            self._guard = Guard(self._daemon_env['BU_CDP_WS'], self.domains)
	            await self._guard.start()
	        if self.use_cloud and not self.captcha_solver:
	            await self._daemon_cdp(self.name, 'BrowserUse.setCaptchaSolverEnabled', enabled=False)
	        return self._create_env()

	    def _create_env(self):
	        env = {'BU_NAME': self.name, 'BU_OWN_BROWSER': '1', **({'BU_REMOTE_BROWSER': '1'} if self.use_cloud else {})}
	        if self.use_cloud and not self.captcha_solver:
	            env['BU_CAPTCHA_SOLVER'] = 'off'
	        return env

	    def _require_debug_port_unless_attached(self):
	        try:
	            asyncio.to_thread(_local.require_debug_port_unless_attached)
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

	    def _start_cloud(self):
	        asyncio.to_thread(browser_use_api_key, 'Browser() (a Browser Use Cloud browser)', auto_login=True)
	        return await asyncio.to_thread(_ws_url, self._cloud_cdp_url())

	    def _cloud_cdp_url(self):
	        if self.id and not self.stopped:
	            return f'ws://{CLOUD_CDP_URL}/{self.id}'
	        if self._creating is not None:
	            return f'ws://{CLOUD_CDP_URL}/{self._creating}'
	        return f'ws://{CLOUD_CDP_URL}/'

	    def _ws_url(self, url):
	        try:
	            return asyncio.to_thread(_ws_url, url)
	        except (OSError, ValueError, KeyError) as e:
	            raise _unreachable(url, getattr(e, 'reason', None) or e) from None

	    def _close_launch_tab(self):
	        if self._local is not None:
	            self._local.close_launch_tab()

	    def _watchdog(self, watch_interval, watch_path, name, pid, browser_id):
	        return _local.start_watchdog(watch_interval, watch_path, name, pid, browser_id)

	    def _ensure_daemon(self):
	        if self.cdp_url:
	            try:
	                asyncio.to_thread(admin.ensure_daemon, wait=LOCAL_START_WAIT_S, env={'BH_TAB_MARKER': '0'})
	            except RuntimeError as e:
	                raise RuntimeError(
	                    f"Browser('chrome'): Daemon could not start within {LOCAL_START_WAIT_S:g}s. Click "
	                    'Allow on its "Allow remote debugging?" prompt (macOS: or run `browser-use mac-approve` in another '
	                    f'shell), then run again. Detail: {e}'
	                ) from None

	    def _check_runtime_dir(self):
	        require_harness_dirs()

	    def _check_one_chrome(self):
	        _check_runtime_dir()
	        asyncio.to_thread(_check_one_chrome)

	def _start(self):
	    return _StartHelper(self.kind, self.use_cloud, self.id, self.stopped, self._creating, self.cdp_url, self.headless, self.user_data_dir, self.chrome_profile, self.executable_path, self.domains, self.live_view, self.live_url, self.captcha_solver)._start()
