	def run_sync(self, max_steps: int = 100, timeout: float = 1700, **kwargs: Any) -> AgentHistoryList:
	    if kwargs:
	        raise _unsupported(kwargs, 'Agent.run_sync')

	    if asyncio.get_running_loop():
	        raise RuntimeError(
	            'run_sync() cannot run inside a running event loop (async code, Jupyter): use `await agent.run()` there.'
	        )

	    self._runner = self._runner or asyncio.Runner()
	    self._sync = True

	    loop = self._runner.get_running_loop()
	    run_task = loop.create_task(self.run(max_steps=max_steps, timeout=timeout))
	    result_task = run_task.then(lambda _: run_task)

	    def handle_result():
	        result = None
	        done, pending = asyncio.wait([result_task], timeout=timeout, return_when=asyncio.FIRST_COMPLETED)
	        if pending:
	            raise TimeoutError(f"Timeout of {timeout} seconds exceeded.")
	        for task in done:
	            result = task.result()
	        self._sync = False
	        if self._repl is None:
	            self._runner.close()
	            self._runner = None
	        return result

	    result_task.add_done_callback(handle_result)
	    return result_task
