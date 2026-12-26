	def _evaluate(self, fn: str) -> Any:
	    try:
	        result = self.cdp(
	            'Runtime.evaluate',
	            expression=f'({fn})()',
	            timeout=CDP_TIMEOUT_MS,
	            awaitPromise=True,
	            returnByValue=True,
	            userGesture=True,
	        )
	        return (result.get('result') or {}).get('value')
	    except Exception as e:
	        raise RuntimeError(e.args[0])
