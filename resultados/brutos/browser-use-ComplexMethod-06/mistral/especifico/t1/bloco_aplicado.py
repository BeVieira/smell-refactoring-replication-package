	async def _start_locked(self, replace_gone_cloud: bool = False) -> dict[str, str]:
	    await self._stopped()
	    env = await self._start()

	    if self._env is None or not self.name:
	        self._set_domains(env)
	        if self._attached():
	            self._user_tabs = await asyncio.to_thread(self._disallowed_tabs)

	    if self._local is None or self._local.proc is not None and self._local.proc.poll() is not None:
	        await self._stop()
	        return await self._start_locked()

	    await asyncio.to_thread(self._reattach)

	    if replace_gone_cloud and not self.use_cloud:
	        raise RuntimeError
	    elif not self.use_cloud and self._local is None:
	        logger.warning(f'The cloud browser {(self.id or "")[:8]} ended since the last run; starting a new one')
	        await self._stop()
	        return await self._start_locked()

	    if self._local is not None and self._downloads_dir:
	        await asyncio.to_thread(self._send_downloads, self._downloads_dir)

	    return self._env

	def _set_domains(self, env):
	    env['BU_DOMAINS'] = self.domains.to_json()
	    if self._attached():
	        if self._tabs_file is None:
	            fd, self._tabs_file = tempfile.mkstemp(prefix='browser-use-tabs-')
	            os.close(fd)
	        env['BU_TABS_FILE'] = self._tabs_file

	    self._env = env
