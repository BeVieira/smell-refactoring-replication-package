	import asyncio
	import contextlib
	import sys
	import uuid
	import webbrowser

	from browser_harness import admin, _ipc as ipc
	from browser_harness._local import LocalBrowser
	from browser_harness._utils import _check_runtime_dir, _check_one_chrome, _local, _unreachable, _ws_url, _daemon_cdp, _install_cleanup, _name_daemon_files, _check_socket_path, _ensure_daemon, _close_launch_tab, _start_watchdog, Guard, record_auth_event, browser_use_api_key

	class Browser:
	    def __init__(self, kind, chrome_profile=None, use_cloud=False, id=None, stopped=False, _creating=None, executable_path=None, headless=False, user_data_dir=None, captcha_solver=None, domains=None, live_view=None, live_url=None):
	        self.kind = kind
	        self.chrome_profile = chrome_profile
	        self.use_cloud = use_cloud
	        self.id = id
	        self.stopped = stopped
	        self._creating = _creating
	        self.executable_path = executable_path
	        self.headless = headless
	        self.user_data_dir = user_data_dir
	        self.captcha_solver = captcha_solver
	        self.domains = domains
	        self.live_view = live_view
	        self.live_url = live_url
	        self._local = None
	        self._daemon_env = {}
	        self._watchdog = None
	        self._guard = None
	        self.name = None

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
	        await self._check_socket_path()

	        _LIVE.add(self)
	        ws = await self._get_ws_url()

	        self._daemon_env = self._create_daemon_env(ws)
	        await asyncio.to_thread(self._ensure_daemon)
	        daemon_pid = await asyncio.to_thread(ipc.identify, self.name, 5.0)
	        await self._setup_watchdog(daemon_pid)
	        await self._setup_guard(ws)

	        if self.use_cloud:
	            record_auth_event('cloud_browser_started')

	        if self.live_view is not False and self.live_url:
	            await self._handle_live_view()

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

	    async def _check_socket_path(self):
	        try:
	            await asyncio.to_thread(_check_socket_path, self.name)
	        except RuntimeError:
	            self.name = None
	            raise

	    async def _get_ws_url(self):
	        if self.cdp_url:
	            try:
	                ws = await asyncio.to_thread(_ws_url, self.cdp_url)
	            except (OSError, ValueError, KeyError) as e:
	                raise _unreachable(self.cdp_url, getattr(e, 'reason', None) or e) from None
	        elif self.use_cloud:
	            ws = await self._start_cloud()
	        else:
	            self._local = LocalBrowser()
	            ws = await asyncio.to_thread(
	                self._local.start,
	                executable_path=self.executable_path,
	                headless=self.headless,
	                user_data_dir=self.user_data_dir,
	                profile=self.chrome_profile,
	            )
	        return ws

	    def _create_daemon_env(self, ws):
	        return {'BU_CDP_WS': ws, 'BH_TAB_MARKER': '0', **({'BU_BROWSER_ID': self.id} if self.id else {})}

	    async def _setup_watchdog(self, daemon_pid):
	        if self._local is not None:
	            self._local.watch(self.name, daemon_pid)
	            await asyncio.to_thread(self._close_launch_tab)
	        else:
	            self._watchdog = _local.start_watchdog(0, '', self.name, daemon_pid, (self.id or '') if self.use_cloud else '')

	    async def _setup_guard(self, ws):
	        if self.domains:
	            self._guard = Guard(ws, self.domains)
	            await asyncio.to_thread(self._guard.start)

	    async def _handle_live_view(self):
	        with contextlib.suppress(OSError, ValueError):
	            print(f'Live view: {self.live_url}', file=sys.stderr)
	            record_auth_event('live_view_printed')
	        if self.live_view:
	            with contextlib.suppress(Exception):
	                webbrowser.open(self.live_url, new=2)

	    def _create_final_env(self):
	        env = {'BU_NAME': self.name, 'BU_OWN_BROWSER': '1', **({'BU_REMOTE_BROWSER': '1'} if self.use_cloud else {})}
	        if self.use_cloud and not self.captcha_solver:
	            env['BU_CAPTCHA_SOLVER'] = 'off'
	        return env
