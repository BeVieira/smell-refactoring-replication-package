	def _evaluate(self, fn: str) -> Any:
		evaluation_result = self._run_cdp_command(fn)
		if self._has_exception(evaluation_result):
			self._raise_exception(evaluation_result)
		return self._get_result_value(evaluation_result)

	def _run_cdp_command(self, fn: str) -> dict:
		return self.cdp(
			'Runtime.evaluate',
			expression=f'({fn})()',
			timeout=CDP_TIMEOUT_MS,
			awaitPromise=True,
			returnByValue=True,
			userGesture=True,
		)

	def _has_exception(self, evaluation_result: dict) -> bool:
		return 'exceptionDetails' in evaluation_result

	def _raise_exception(self, evaluation_result: dict) -> None:
		exception_details = evaluation_result['exceptionDetails']
		exception_description = (exception_details.get('exception') or {}).get('description') or exception_details.get('text')
		raise RuntimeError(exception_description)

	def _get_result_value(self, evaluation_result: dict) -> Any:
		return (evaluation_result.get('result') or {}).get('value')
