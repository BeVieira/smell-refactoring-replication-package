	def _evaluate(self, fn: str) -> Any:
	    response = self.cdp(
	        'Runtime.evaluate',
	        expression=f'({fn})()',
	        timeout=CDP_TIMEOUT_MS,
	        awaitPromise=True,
	        returnByValue=True,
	        userGesture=True,
	    )
	    if exception_details := response.get('exceptionDetails'):
	        self._handle_exception(exception_details)
	    return response.get('result', {}).get('value')

	def _handle_exception(self, exception_details: dict):
	    exception = exception_details.get('exception', {})
	    description = exception.get('description', exception_details.get('text'))
	    raise RuntimeError(description)
