	MAGIC_NUMBER_800 = 800
	MAGIC_NUMBER_80 = 80
	MAGIC_NUMBER_1500 = 1500
	MAGIC_NUMBER_3000 = 3000
	MAGIC_NUMBER_20 = 20
	MAGIC_NUMBER_40 = 40
	MAGIC_NUMBER_0_02 = 0.02


	def settle(self, cap_ms: float = MAGIC_NUMBER_800, quiet_ms: float = MAGIC_NUMBER_80, since: float = 0) -> dict:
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
				return sum(now() - t < MAGIC_NUMBER_1500 for t in self.inflight.get(session, {}).values())

		def net_busy() -> bool:
			nonlocal pending
			try:
				self._pump()
			except Exception:
				pass
			pending = inflight()
			return pending > 0 or ((now() - self.last_net.get(session, 0)) if session else quiet) < quiet

		while now() - start < limit:
			try:
				probe = self._probe()
				if probe['ready'] == 'loading':
					limit = max(cap, MAGIC_NUMBER_3000)  # navigations need longer than in-page updates
				probe['idle'] = min(probe['idle'], now() - (since or start))  # quiet must be observed after this action began
				if probe['ready'] != 'loading' and probe['idle'] >= quiet and not net_busy():
					return {'why': 'quiet', 'pending': pending, 'ms': now() - start, 'probe': probe}
			except Exception as e:
				# Navigation in progress: wait for the new document. Anything else ends the wait, never the action.
				if not is_context_loss(e):
					return {'why': 'error', 'pending': pending, 'ms': now() - start}
				probe = None
			# Probe again once the DOM can have been quiet for quiet_ms; wait out in-flight requests here, not in the page.
			time.sleep((max(MAGIC_NUMBER_20, quiet - probe['idle']) if probe and probe['ready'] != 'loading' else MAGIC_NUMBER_40) / 1000)
			while probe and probe['idle'] >= quiet and net_busy() and now() - start < limit:
				time.sleep(MAGIC_NUMBER_0_02)
		return {'why': 'cap', 'pending': inflight(), 'ms': now() - start}
