	def settle(self, cap_ms: float = 800, quiet_ms: float = 80, since: float = 0) -> dict:
		"""Event-based wait, never a fixed sleep: document parsed, no fresh in-flight requests
		(older than 1.5 s are treated as long-poll/analytics), and no DOM mutation for quiet_ms. Bounded by cap_ms."""
		cap, quiet, start = cap_ms, quiet_ms, now()
		try:
			session = self._track_network()
		except Exception:
			session = None
		limit, pending, probe = cap, 0, None

		def inflight() -> int:
			if not session:
				return 0
			with self._lock:
				return sum(now() - t < LONG_POLL_THRESHOLD for t in self.inflight.get(session, {}).values())

		def net_busy() -> bool:
			nonlocal pending
			try:
				self._pump()
			except Exception:
				pass
			pending = inflight()
			return pending > 0 or ((now() - self.last_net.get(session, 0)) if session else quiet) < quiet

		def is_settled(probe):
			return probe['ready'] != 'loading' and probe['idle'] >= quiet and not net_busy()

		def settle_timeout(start, limit):
			while now() - start < limit:
				try:
					probe = self._probe()
					if is_settled(probe):
						return {'why': 'quiet', 'pending': pending, 'ms': now() - start, 'probe': probe}
				except Exception as e:
					if not is_context_loss(e):
						return {'why': 'error', 'pending': pending, 'ms': now() - start}
				time.sleep((max(20, quiet - probe['idle']) if probe else 40) / 1000)
			return {'why': 'cap', 'pending': inflight(), 'ms': now() - start}

		return settle_timeout(start, cap)
