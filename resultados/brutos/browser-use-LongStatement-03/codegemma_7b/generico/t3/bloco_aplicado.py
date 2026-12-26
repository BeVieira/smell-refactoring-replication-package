	def run_sync(self, max_steps: int = 100, timeout: float = 1700, **kwargs: Any) -> AgentHistoryList:
		"""run() without async. One event loop serves every run_sync() while the REPL lives (Browser(keep_alive=True)),
		because the REPL worker's pipes belong to the loop that started it; close_sync() ends it."""
		if kwargs:
			raise _unsupported(kwargs, 'Agent.run_sync')
		try:
			asyncio.get_running_loop()
		except RuntimeError:
			pass  # no loop running here: run_sync() is the right call
		else:
			raise RuntimeError(
				'run_sync() cannot run inside a running event loop (async code, Jupyter): use `await agent.run()` there.'
			)
		if self._runner is None:
			self._runner = asyncio.Runner()
		self._sync = True
		try:
			return self._runner.run(self._run(max_steps=max_steps, timeout=timeout))
		finally:
			self._sync = False
			if self._repl is None:
				self._runner.close()
				self._runner = None

	async def _run(self, max_steps: int, timeout: float) -> AgentHistoryList:
		return await self.run(max_steps=max_steps, timeout=timeout)
