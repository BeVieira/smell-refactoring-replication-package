	class Constants:
	    LOCAL_START_WAIT_S = 8
	    BH_TAB_MARKER = '0'

	async def _start(self) -> dict[str, str]:
	    # ... (rest of the code remains the same)
	    await asyncio.to_thread(admin.ensure_daemon, wait=Constants.LOCAL_START_WAIT_S, env={Constants.BH_TAB_MARKER: '0'})
	    # ... (rest of the code remains the same)
