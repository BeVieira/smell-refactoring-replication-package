	def _evaluate(self, fn: str) -> Any:
	    r = self.cdp(
	        'Runtime.evaluate',
	        expression=f'({fn})()',
	        timeout=CDP_TIMEOUT_MS,
	        awaitPromise=True,
	        returnByValue=True,
	        userGesture=True,
	    )
	    exception_details = r.get('exceptionDetails')
	    if exception_details:
	        d = exception_details
	        raise RuntimeError((d.get('exception') or {}).get('description') or d.get('text'))
	    result = r.get('result')
	    value = result and result.get('value')
	    return value
