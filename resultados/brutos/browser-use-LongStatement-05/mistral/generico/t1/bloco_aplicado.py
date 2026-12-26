	from typing import Any, Dict

	class RuntimeError(Exception):
	    def __init__(self, message: str):
	        super().__init__(message)

	def _evaluate(self, fn: str) -> Any:
	    result = self.cdp('Runtime.evaluate',
	                       dict(
	                           expression=f'({fn})()',
	                           timeout=CDP_TIMEOUT_MS,
	                           awaitPromise=True,
	                           returnByValue=True,
	                           userGesture=True
	                       ))

	    if result.get('exceptionDetails'):
	        exception_details = result['exceptionDetails']
	        raise RuntimeError(exception_details.get('exception')['description'] or exception_details['text'])

	    result_value = result.get('result').get('value')
	    if not isinstance(result_value, dict):
	        return result_value
	    if 'exception' in result_value:
	        raise RuntimeError(result_value['exception']['description'] or result_value['exception']['text'])
	    return result_value.get('value')
