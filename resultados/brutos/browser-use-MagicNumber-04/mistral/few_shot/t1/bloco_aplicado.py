	CAP_MS = 800
	QUIET_MS = 80
	IDLE_POLL_MS = 20
	LONG_POLL_MS = 3000

	def settle(self, cap_ms=CAP_MS, quiet_ms=QUIET_MS, since=0) -> dict:
	    cap, quiet, start = cap_ms, quiet_ms, now()
	    ...
	    def inflight() -> int:
	        if not session:
	            return 0
	        with self._lock:
	            return sum(now() - t < 1500 for t in self.inflight.get(session, {}).values())
	    ...
	    def net_busy() -> bool:
	        nonlocal pending
	        try:
	            self._pump()
	        except Exception:
	            pass
	        pending = inflight()
	        return pending > 0 or ((now() - self.last_net.get(session, 0)) if session else quiet) < quiet
	    ...
	    while now() - start < cap:
	        ...
	        # Probe again once the DOM can have been quiet for quiet_ms; wait out in-flight requests here, not in the page.
	        time.sleep((max(IDLE_POLL_MS, quiet - probe['idle']) if probe and probe['ready'] != 'loading' else LONG_POLL_MS) / 1000)
	        while probe and probe['idle'] >= quiet and net_busy() and now() - start < cap:
	            time.sleep(0.02)
	    ...
