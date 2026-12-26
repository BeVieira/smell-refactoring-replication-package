	def _evaluate(self, fn: str) -> Any:
		evaluation_result = self.cdp(
			'Runtime.evaluate',
			expression=f'({fn})()',
			timeout=CDP_TIMEOUT_MS,
			awaitPromise=True,
			returnByValue=True,
			userGesture=True,
		)
		if evaluation_result.get('exceptionDetails'):
			exception_details = evaluation_result['exceptionDetails']
			exception_description = (exception_details.get('exception') or {}).get('description') or exception_details.get('text')
			raise RuntimeError(exception_description)
		return (evaluation_result.get('result') or {}).get('value')
