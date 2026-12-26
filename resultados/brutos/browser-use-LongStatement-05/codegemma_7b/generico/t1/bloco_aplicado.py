	def _evaluate(self, fn: str) -> Any:
	    try:
	        result = self.cdp(
	            'Runtime.evaluate',
	            expression=f'({fn})()',
	            timeout=CDP_TIMEOUT_MS,
	            awaitPromise=True,
	            returnByValue=True,
	            userGesture=True,
	        )['result']['value']
	        return result
	    except Exception as e:
	        raise RuntimeError(str(e)) from e
