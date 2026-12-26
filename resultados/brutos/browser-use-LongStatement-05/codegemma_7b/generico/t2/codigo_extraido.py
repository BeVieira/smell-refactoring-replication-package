	def _evaluate(self, fn: str) -> Any:
	    try:
	        return self.cdp(
	            'Runtime.evaluate',
	            expression=f'({fn})()',
	            timeout=CDP_TIMEOUT_MS,
	            awaitPromise=True,
	            returnByValue=True,
	            userGesture=True,
	        )['result']['value']
	    except Exception as e:
	        raise RuntimeError(str(e)) from e

