	async def _start(self) -> dict[str, str]:
	    require_harness_dirs()
	    from browser_harness import admin

	    def _run_in_thread(coroutine):
	        asyncio.create_task(coroutine)

	    if self.kind == 'chrome' and self.chrome_profile is None:
	        _check_runtime_dir()
	        _run_in_thread(_check_one_chrome)
	        await asyncio.to_thread(_local.require_debug_port_unless_attached)
	        await asyncio.to_thread(admin.ensure_daemon, wait=LOCAL_START_WAIT_S, env={'BH_TAB_MARKER': '0'})
	        # ... (rest of the original code)

	    # ... (rest of the original code with _run_in_thread replacing asyncio.to_thread)
