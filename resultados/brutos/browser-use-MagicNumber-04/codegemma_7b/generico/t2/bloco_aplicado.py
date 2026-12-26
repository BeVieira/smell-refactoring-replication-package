	from time import sleep, time

	def settle(self, cap_ms: float = 800, quiet_ms: float = 80, since: float = 0) -> dict:
	    """Event-based wait, never a fixed sleep."""
	    start = time()
	    cap, quiet = cap_ms, quiet_ms

	    def is_ready(probe):
	        return probe['ready'] != 'loading' and probe['idle'] >= quiet

	    def is_quiet(probe):
	        return is_ready(probe) and not net_busy()

	    def net_busy():
	        try:
	            self._pump()
	        except Exception:
	            pass
	        return inflight() > 0 or (time() - self.last_net.get(session, 0)) < quiet

	    def inflight():
	        if not session:
	            return 0
	        with self._lock:
	            return sum(time() - t < 1500 for t in self.inflight.get(session, {}).values())

	    def wait_for_quiet(probe):
	        while not is_quiet(probe):
	            sleep((max(20, quiet - probe['idle']) if probe else 40) / 1000)
	            probe = self._probe()

	    session = self._track_network()
	    limit, pending = cap, inflight()

	    while time() - start < limit:
	        probe = self._probe()
	        if is_ready(probe):
	            probe['idle'] = min(probe['idle'], time() - (since or start))
	            wait_for_quiet(probe)
	            return {'why': 'quiet', 'pending': pending, 'ms': time() - start, 'probe': probe}

	        if is_context_loss(probe):
	            return {'why': 'error', 'pending': pending, 'ms': time() - start}

	    return {'why': 'cap', 'pending': inflight(), 'ms': time() - start}
