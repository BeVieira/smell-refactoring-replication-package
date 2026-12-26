	def _evaluate(self, fn: str) -> Any:
	    cdp_args = {
	        'expression': f'({fn})()',
	        'timeout': CDP_TIMEOUT_MS,
	        'awaitPromise': True,
	        'returnByValue': True,
	        'userGesture': True,
	    }
	    r = self.cdp('Runtime.evaluate', **cdp_args)

	    if r.get('exceptionDetails'):
	        exception_details = r['exceptionDetails']
	        raise RuntimeError((exception_details.get('exception') or {}).get('description') or exception_details.get('text'))

	    result = r.get('result')
	    if result:
	        return result.get('value')
