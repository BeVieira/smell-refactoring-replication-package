	async def _start_locked(self, replace_gone_cloud: bool = False) -> dict[str, str]:
	    await self._stopped()
	    if not self._should_start():
	        return self._env

	    env = await self._start()
	    if self.domains:
	        await self._handle_domains(env)

	    self._env = env
	    if self._local is not None and self._local.proc is not None and self._local.proc.poll() is not None:
	        await self._stop()
	        return await self._start_locked()

	    await self._reattach_or_replace_cloud(replace_gone_cloud)
	    if self._local is not None and self._downloads_dir:
	        await asyncio.to_thread(self._send_downloads, self._downloads_dir)

	    return self._env

	def _should_start(self) -> bool:
	    return self._env is None or not self.name

	async def _handle_domains(self, env: dict[str, str]) -> None:
	    if self._user_tabs is None and self._attached():
	        self._user_tabs = await asyncio.to_thread(self._disallowed_tabs)
	    env['BU_DOMAINS'] = self.domains.to_json()
	    if self._attached():
	        if self._tabs_file is None:
	            fd, self._tabs_file = tempfile.mkstemp(prefix='browser-use-tabs-')
	            os.close(fd)
	        env['BU_TABS_FILE'] = self._tabs_file

	async def _reattach_or_replace_cloud(self, replace_gone_cloud: bool) -> None:
	    try:
	        await asyncio.to_thread(self._reattach)
	    except RuntimeError:
	        if not (replace_gone_cloud and self.use_cloud):
	            raise
	        logger.warning(f'The cloud browser {(self.id or "")[:8]} ended since the last run; starting a new one')
	        await self._stop()
	        await self._start_locked()
