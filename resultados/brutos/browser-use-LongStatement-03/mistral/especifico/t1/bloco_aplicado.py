	def _run_sync_helper(agent, max_steps, timeout):
	    if agent._repl is None:
	        asyncio_loop = asyncio.get_running_loop()
	        if asyncio_loop:
	            raise RuntimeError(
	                'run_sync() cannot run inside a running event loop (async code, Jupyter): use `await agent.run()` there.'
	            )
	        else:
	            asyncio_runner = asyncio.Runner()
	        agent._sync = True
	        try:
	            return asyncio_runner.run(agent.run(max_steps=max_steps, timeout=timeout))
	        finally:
	            agent._sync = False
	            if asyncio_runner:
	                asyncio_runner.close()
	                agent._runner = None

	def run_sync(self, max_steps: int = 100, timeout: float = 1700, **kwargs: Any) -> AgentHistoryList:
	    if kwargs:
	        raise _unsupported(kwargs, 'Agent.run_sync')
	    try:
	        asyncio.get_running_loop()
	    except RuntimeError:
	        pass
	    else:
	        raise RuntimeError(
	            'run_sync() cannot run inside a running event loop (async code, Jupyter): use `await agent.run()` there.'
	        )
	    self._runner = self._runner or _run_sync_helper
