	def settle(self, cap_ms=800, quiet_ms=80, since=0) -> dict:
	    cap, quiet, start = cap_ms, quiet_ms, time.time()

	    def inflight() -> int:
	        if not self._session:
	            return 0
	        with self._lock:
	            return sum(time.time() - t < 1500 for t in self.inflight.get(self._session, {}).values())

	    def net_busy() -> bool:
	        nonlocal pending
	        try:
	            self._pump()
	        except Exception:
	            pass
	        pending = inflight()
	        return pending > 0 or ((time.time() - self._last_net.get(self._session, 0)) if self._session else quiet) < quiet

	    self._session = self._track_network()
	    limit, pending, probe = cap, 0, None

	    while time.time() - start < limit:
	        try:
	            probe = self._probe()
	            if probe['ready'] == 'loading':
	                limit = max(cap, 3000)  # navigations need longer than in-page updates
	            probe['idle'] = min(probe['idle'], (since or start) if since else time.time() - start)  # quiet must be observed after this action began
	            if probe['ready'] != 'loading' and probe['idle'] >= quiet and not net_busy():
	                return {'why': 'quiet', 'pending': pending, 'ms': time.time() - start, 'probe': probe}
	        except Exception as e:
	            # Navigation in progress: wait for the new document. Anything else ends the wait, never the action.
	            if not is_context_loss(e):
	                return {'why': 'error', 'pending': pending, 'ms': time.time() - start}
	            probe = None
	        # Probe again once the DOM can have been quiet for quiet_ms; wait out in-flight requests here, not in the page.
	        time.sleep((max(20, quiet - probe['idle']) if probe and probe['ready'] != 'loading' else 40) / 1000)
	        while probe and probe['idle'] >= quiet and net_busy() and time.time() - start < limit:
	            time.sleep(0.02)
	    return {'why': 'cap', 'pending': inflight(), 'ms': time.time() - start}
