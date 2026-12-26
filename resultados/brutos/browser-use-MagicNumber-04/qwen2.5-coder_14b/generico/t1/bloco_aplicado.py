	import time

	class SettleHelper:
	    def __init__(self, cap_ms: float, quiet_ms: float, since: float):
	        self.cap = cap_ms
	        self.quiet = quiet_ms
	        self.start = now()
	        self.session = None
	        self.limit = cap_ms
	        self.pending = 0
	        self.probe = None

	    def setup_session(self):
	        try:
	            self.session = self._track_network()
	        except Exception:
	            self.session = None

	    def inflight(self) -> int:
	        if not self.session:
	            return 0
	        with self._lock:
	            return sum(now() - t < 1500 for t in self.inflight.get(self.session, {}).values())

	    def net_busy(self) -> bool:
	        try:
	            self._pump()
	        except Exception:
	            pass
	        self.pending = self.inflight()
	        return self.pending > 0 or ((now() - self.last_net.get(self.session, 0)) if self.session else self.quiet) < self.quiet

	    def wait_for_quiet(self):
	        while now() - self.start < self.limit:
	            try:
	                self.probe = self._probe()
	                if self.probe['ready'] == 'loading':
	                    self.limit = max(self.cap, 3000)
	                self.probe['idle'] = min(self.probe['idle'], now() - (self.since or self.start))
	                if self.probe['ready'] != 'loading' and self.probe['idle'] >= self.quiet and not self.net_busy():
	                    return {'why': 'quiet', 'pending': self.pending, 'ms': now() - self.start, 'probe': self.probe}
	            except Exception as e:
	                if not is_context_loss(e):
	                    return {'why': 'error', 'pending': self.pending, 'ms': now() - self.start}
	                self.probe = None
	            time.sleep((max(20, self.quiet - self.probe['idle']) if self.probe and self.probe['ready'] != 'loading' else 40) / 1000)
	            while self.probe and self.probe['idle'] >= self.quiet and self.net_busy() and now() - self.start < self.limit:
	                time.sleep(0.02)
	        return {'why': 'cap', 'pending': self.inflight(), 'ms': now() - self.start}

	def now():
	    return time.time()

	def is_context_loss(e):
	    # Placeholder for actual implementation
	    return False

	class YourClass:
	    def __init__(self):
	        self.inflight = {}
	        self.last_net = {}
	        self._lock = None

	    def _track_network(self):
	        # Placeholder for actual implementation
	        pass

	    def _pump(self):
	        # Placeholder for actual implementation
	        pass

	    def _probe(self):
	        # Placeholder for actual implementation
	        return {'ready': 'idle', 'idle': 0}

	    def settle(self, cap_ms: float = 800, quiet_ms: float = 80, since: float = 0) -> dict:
	        helper = SettleHelper(cap_ms, quiet_ms, since)
	        helper.setup_session()
	        return helper.wait_for_quiet()
