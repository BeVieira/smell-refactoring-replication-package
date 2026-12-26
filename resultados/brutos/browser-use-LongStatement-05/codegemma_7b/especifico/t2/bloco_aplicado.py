	def _evaluate(self, fn: str) -> Any:
	    result = self.cdp(
	        'Runtime.evaluate',
	        expression=f'({fn})()',
	        timeout=CDP_TIMEOUT_MS,
	        awaitPromise=True,
	        returnByValue=True,
	        userGesture=True,
	    )

	    if result.get('exceptionDetails'):
	        raise RuntimeError(result['exceptionDetails']['text'])

	    return (result.get('result') or {}).get('value')
