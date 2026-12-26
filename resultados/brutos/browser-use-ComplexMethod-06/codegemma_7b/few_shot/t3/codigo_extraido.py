	async def _start_locked(self, replace_gone_cloud: bool = False) -> dict[str, str]:
		"""start() under self._lock. replace_gone_cloud: a kept-alive cloud browser that ended between runs (cloud_timeout,
		a stop from the dashboard) is replaced by a new one, as a dead local Chrome is; mid-run (reattach) it raises."""
		await self._stopped()
		if self._env is None or not self.name:  # Browser('chrome'): ensuring the shared daemon is idempotent
			env = await self._start()
			self._env = env
		else:
			try:
				await self._reattach()
			except RuntimeError:
				if not (replace_gone_cloud and self.use_cloud):
					raise
				await self._stop()  # every later start() raised until the caller ran browser.stop()
				self._env = await self._start()  # Refactored: new start() call
		if self._local is not None and self._downloads_dir:  # Chrome forgets it when the connection that set it closes
			await asyncio.to_thread(self._send_downloads, self._downloads_dir)
		return self._env
