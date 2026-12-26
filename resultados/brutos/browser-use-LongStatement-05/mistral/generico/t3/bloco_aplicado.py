	class RuntimeError(Exception):
	    def __init__(self, message: str):
	        super().__init__(message)

	def _evaluate(self, fn: str) -> Any:
	    result = self.cdp('Runtime.evaluate', {
	        'expression': f'({fn})()',
	        'timeout': CDP_TIMEOUT_MS,
	        'awaitPromise': True,
	        'returnByValue': True,
	        'userGesture': True
	    })

	    exception_details = result.get('exceptionDetails')
	    if exception_details:
	        exception_description = exception_details.get('exception')['description'] or exception_details['text']
	        raise RuntimeError(exception_description)

	    result_value = result.get('result').get('value')
	    if not isinstance(result_value, dict):
	        return result_value

	    exception_value = result_value.get('exception')
	    if exception_value:
	        exception_description = exception_value.get('description') or exception_value['text']
	        raise RuntimeError(exception_description)

	    value = result_value.get('value')
	    return value

	    # Helper function to handle exception details
	    def _get_exception_description(exception_details):
	        return exception_details.get('exception')['description'] or exception_details['text']
