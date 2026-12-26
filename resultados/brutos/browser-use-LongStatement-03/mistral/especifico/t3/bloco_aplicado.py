	def _run_sync_helper(agent, max_steps, timeout):
	    if agent._repl is None:
	        if asyncio.get_running_loop():
	            raise RuntimeError(
	                'run_sync() cannot run inside a running event loop (async code, Jupyter): use `await agent.run()` there.'
	            )
	        asyncio_runner = asyncio.Runner(debug=agent._debug)
	        agent._sync = True
	        async_task = agent.run(max_steps=max_steps, timeout=timeout)
	        result = asyncio_runner.run(async_task)
	        agent._sync = False
	        asyncio_runner.close()
	        agent._runner = None
	        return result

	def run_sync(self, max_steps: int = 100, timeout: float = 1700, **kwargs: Any) -> AgentHistoryList:
	    if kwargs:
	        raise _unsupported(kwargs, 'Agent.run_sync')
	    try:
	        asyncio_loop = asyncio.get_running_loop()
	    except RuntimeError:
	        pass
	    else:
	        if asyncio_loop:
	            raise RuntimeError(
	                'run_sync() cannot run inside a running event loop (async code, Jupyter): use `await agent.run()` there.'
	            )
	    self._runner = self._runner or _run_sync_helper
