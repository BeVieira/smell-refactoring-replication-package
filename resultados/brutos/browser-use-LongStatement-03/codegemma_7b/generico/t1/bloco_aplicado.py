	import asyncio

	class Agent:
	    async def run_sync(self, max_steps: int = 100, timeout: float = 1700, **kwargs: Any) -> AgentHistoryList:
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
	        runner = asyncio.Runner()
	        try:
	            return await runner.run(self.run(max_steps=max_steps, timeout=timeout))
	        finally:
	            if self._repl is None:
	                runner.close()
