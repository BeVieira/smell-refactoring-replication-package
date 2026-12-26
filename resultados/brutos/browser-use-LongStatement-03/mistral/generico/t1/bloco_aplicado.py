	from typing import Any, Callable, List
	import asyncio

	class Agent:
	    def __init__(self):
	        self._runner = None
	        self._sync = False
	        self._repl = None

	    async def _run(self, max_steps: int = 100, timeout: float = 1700, **kwargs: Any) -> List[Any]:
	        if kwargs:
	            raise RuntimeError(f'Unsupported kwargs: {kwargs}', 'Agent.run_sync')
	        return self.run(max_steps=max_steps, timeout=timeout)

	    def _ensure_loop_not_running(self):
	        try:
	            asyncio.get_running_loop()
	        except RuntimeError:
	            pass
	        else:
	            raise RuntimeError(
	                'run_sync() cannot run inside a running event loop (async code, Jupyter): use `await agent.run()` there.'
	            )

	    def run_sync(self, max_steps: int = 100, timeout: float = 1700, **kwargs: Any) -> List[Any]:
	        self._ensure_loop_not_running()
	        self._sync = True
	        self._runner = self._runner or asyncio.Runner()
	        try:
	            result = self._runner.run(self._run(max_steps, timeout))
	        finally:
	            self._sync = False
	            if self._repl is None:
	                self._runner.close()
	                self._runner = None
	        return list(result)
