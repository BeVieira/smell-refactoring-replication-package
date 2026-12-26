	def _evaluate(self, fn: str) -> Any:
	    evaluation_params = {
	        'expression': f'({fn})()',
	        'timeout': CDP_TIMEOUT_MS,
	        'awaitPromise': True,
	        'returnByValue': True,
	        'userGesture': True,
	    }

	    r = self.cdp('Runtime.evaluate', **evaluation_params)
	    exception_details = r.get('exceptionDetails')
	    if exception_details:
	        d = exception_details
	        raise RuntimeError((d.get('exception') or {}).get('description') or d.get('text'))
	    result = r.get('result')
	    value = result and result.get('value')
	    return value
