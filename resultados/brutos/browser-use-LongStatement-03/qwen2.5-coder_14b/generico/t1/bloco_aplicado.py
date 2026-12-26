	import asyncio
	from typing import Any

	class Agent:
	    def run_sync(self, max_steps: int = 100, timeout: float = 1700, **kwargs: Any) -> 'AgentHistoryList':
	        if kwargs:
	            raise _unsupported(kwargs, 'Agent.run_sync')
        
	        if asyncio.get_running_loop():
	            raise RuntimeError(
	                'run_sync() cannot run inside a running event loop (async code, Jupyter): use `await agent.run()` there.'
	            )
        
	        self._runner = self._runner or asyncio.Runner()
	        self._sync = True
	        try:
	            return self._runner.run(self.run(max_steps=max_steps, timeout=timeout))
	        finally:
	            self._sync = False
	            if not self._repl:
	                self._runner.close()
	                self._runner = None
