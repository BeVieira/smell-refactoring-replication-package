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

	class LocalBrowser(LocalBrowserBase):
	    def watch(self, name, daemon_pid):
	        super().watch(name, daemon_pid)
	        asyncio.create_task(self._close_launch_tab())

	async def _start(self) -> Dict[str, str]:
	    require_harness_dirs()

	    local_browser = LocalBrowser()

	    if self.kind == 'chrome' and self.chrome_profile is None:
	        _check_runtime_dir()
	        await asyncio.to_thread(_check_one_chrome)
	        await asyncio.to_thread(local_browser.require_debug_port_unless_attached)
	        await asyncio.to_thread(ensure_daemon, wait=LOCAL_START_WAIT_S, env={'BH_TAB_MARKER': '0'})

	        if not await asyncio.to_thread(local_browser._local.is_attached):
	            raise RuntimeError(
	                f"Browser('chrome'): Chrome did not allow remote debugging within {LOCAL_START_WAIT_S:g}s. Click "
	                'Allow on its "Allow remote debugging?" prompt (macOS: or run `browser-use mac-approve` in another '
	                f'shell), then run again. Detail: {e}'
	            ) from None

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
	        _check_socket_path(self.name)
	    except RuntimeError:
	        self.name = None
	        raise

	    _LIVE.add(self)

	    if self.cdp_url:
	        try:
	            ws = await asyncio.to_thread(_ws_url, self.cdp_url)
	        except (OSError, ValueError, KeyError) as e:
	            raise _unreachable(self.cdp_url, getattr(e, 'reason', None) or e) from None
	    elif self.use_cloud:
	        ws = await self._start_cloud()
	    else:
	        local_browser.start(
	            executable_path=self.executable_path,
	            headless=self.headless,
	            user_data_dir=self.user_data_dir,
	            profile=self.chrome_profile,
	        )
	        ws = local_browser._local.ws

	    self._daemon_env = {
	        'BU_CDP_WS': ws,
	        'BH_TAB_MARKER': '0',
	        **({'BU_BROWSER_ID': self.id} if self.id else {})
	    }

	    await asyncio.to_thread(self._ensure_daemon)

	    daemon_pid = await asyncio.to_thread(ipc.identify, self.name, 5.0)
	    local_browser.watch(self.name, daemon_pid)

	    if self.domains:
	        self._guard = Guard(ws, self.domains)
	        await asyncio.to_thread(self._guard.start)

	    if self.use_cloud and not self.captcha_solver:
	        await asyncio.to_thread(_daemon_cdp, self.name, 'BrowserUse.setCaptchaSolverEnabled', enabled=False)

	    env = {
	        'BU_NAME': self.name,
	        'BU_OWN_BROWSER': '1',
	        **({'BU_REMOTE_BROWSER': '1'} if self.use_cloud else {})
	    }

	    if self.use_cloud and not self.captcha_solver:
	        env['BU_CAPTCHA_SOLVER'] = 'off'

	    return env
