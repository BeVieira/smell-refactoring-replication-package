	async def _start_locked(self, replace_gone_cloud: bool = False) -> dict[str, str]:
		"""start() under self._lock. replace_gone_cloud: a kept-alive cloud browser that ended between runs (cloud_timeout,
		a stop from the dashboard) is replaced by a new one, as a dead local Chrome is; mid-run (reattach) it raises."""
		await self._stopped()
		if self._env is None or not self.name:  # Browser('chrome'): ensuring the shared daemon is idempotent
			env = await self._start()
			self._env = env
		elif self._local is not None and self._local.proc is not None and self._local.proc.poll() is not None:
			await self._stop()  # the Chrome this Browser launched died (crash, OOM, kill): launch a new one
			return await self._start_locked()
		else:
			try:
				await asyncio.to_thread(self._reattach)
			except RuntimeError:
				if not (replace_gone_cloud and self.use_cloud):
					raise
				logger.warning(f'The cloud browser {(self.id or "")[:8]} ended since the last run; starting a new one')
				await self._stop()  # every later start() raised until the caller ran browser.stop()
				return await self._start_locked()
		if self._local is not None and self._downloads_dir:  # Chrome forgets it when the connection that set it closes
			await asyncio.to_thread(self._send_downloads, self._downloads_dir)
		return self._env

	async def _start(self) -> dict[str, str]:
		# ... original _start() implementation ...
		pass

	async def _reattach(self) -> None:
		# ... original _reattach() implementation ...
		pass

	async def _send_downloads(self, downloads_dir: str) -> None:
		# ... original _send_downloads() implementation ...
		pass
