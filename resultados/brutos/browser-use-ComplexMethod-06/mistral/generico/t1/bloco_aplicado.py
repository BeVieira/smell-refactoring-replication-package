	class Browser:
	    # ... (existing code before _start_locked)

	    async def _start_locked(self, replace_gone_cloud: bool = False) -> dict[str, str]:
	        await self._stopped()
	        if not self._initialized:
	            self._env = await self._start()
	            if self.domains:
	                if self._user_tabs is None and self._attached():
	                    self._user_tabs = await asyncio.to_thread(self._disallowed_tabs)
	                self._env['BU_DOMAINS'] = self.domains.to_json()
	                if self._attached():
	                    if self._tabs_file is None:
	                        self._tabs_file = tempfile.mkdtemp(prefix='browser-use-tabs-')
	                    self._env['BU_TABS_FILE'] = self._tabs_file
	            self._initialized = True
	        elif self._local and self._local.proc and self._local.proc.poll() is not None:
	            await self._stop()
	            await self._start_locked()
	        else:
	            try:
	                await asyncio.to_thread(self._reattach)
	            except RuntimeError:
	                if not (replace_gone_cloud and self.use_cloud):
	                    raise
	                logger.warning(f'The cloud browser {(self.id or "")[:8]} ended since the last run; starting a new one')
	                await self._stop()
	                await self._start_locked()
	        if self._local and self._downloads_dir:
	            await asyncio.to_thread(self._send_downloads, self._downloads_dir)
	        return self._env

	    def _initialized(self) -> bool:
	        return self._env is not None and self._initialized_at is not None

	    def _initialized_at(self) -> float:
	        return self._initialized_at

	    def _set_initialized_at(self, timestamp: float) -> None:
	        self._initialized_at = timestamp
