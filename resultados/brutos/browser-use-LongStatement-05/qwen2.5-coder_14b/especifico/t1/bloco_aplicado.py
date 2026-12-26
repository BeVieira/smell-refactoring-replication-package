	def _evaluate(self, fn: str) -> Any:
	    evaluate_params = {
	        'expression': f'({fn})()',
	        'timeout': CDP_TIMEOUT_MS,
	        'awaitPromise': True,
	        'returnByValue': True,
	        'userGesture': True,
	    }
	    r = self.cdp('Runtime.evaluate', **evaluate_params)
	    if r.get('exceptionDetails'):
	        exception_details = r['exceptionDetails']
	        exception_description = (exception_details.get('exception') or {}).get('description')
	        exception_text = exception_details.get('text')
	        raise RuntimeError(exception_description or exception_text)
	    return (r.get('result') or {}).get('value')
