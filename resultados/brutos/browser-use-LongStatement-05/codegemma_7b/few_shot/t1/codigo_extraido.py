	def _evaluate(self, fn: str) -> Any:
		try:
			r = self.cdp(
				'Runtime.evaluate',
				expression=f'({fn})()',
				timeout=CDP_TIMEOUT_MS,
				awaitPromise=True,
				returnByValue=True,
				userGesture=True,
			)
			return (r.get('result') or {}).get('value')
		except Exception as e:
			raise RuntimeError(str(e))
