	class AsyncRunner:
	    def __init__(self):
	        self._runner = None
	        self._sync = False
	        self._repl = None

	    async def run_sync(self, max_steps: int = 100, timeout: float = 1700, *args, **kwargs):
	        if kwargs:
	            raise _unsupported(kwargs, 'Agent.run_sync')

	        if asyncio.get_running_loop():
	            raise RuntimeError(
	                'run_sync() cannot run inside a running event loop (async code, Jupyter): use `await agent.run()` there.'
	            )

	        self._sync = True
	        self._runner = self._runner or asyncio.Runner()
	        try:
	            task = self._runner.create_task(self.run(*args, max_steps=max_steps, timeout=timeout))
	            result = await task
	        finally:
	            self._sync = False
	            if not self._repl:
	                self._runner.close()
	                self._runner = None
	        return result
