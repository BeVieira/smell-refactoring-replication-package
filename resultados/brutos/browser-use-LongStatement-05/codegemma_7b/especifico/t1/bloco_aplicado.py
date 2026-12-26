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
	        exception_details = result['exceptionDetails']
	        raise RuntimeError(
	            (exception_details.get('exception') or {}).get('description') or exception_details.get('text')
	        )

	    return (result.get('result') or {}).get('value')
