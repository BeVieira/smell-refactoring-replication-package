def described(e: BaseException) -> str:
	"""The run's error line."""
	text = f'{type(e).__name__}: {e}'
	if isinstance(e, ModelConnectionError):
		text = _describe_model_connection_error(e, text)
	return text

def _describe_model_connection_error(e: ModelConnectionError, text: str) -> str:
	root, seen = e, {id(e)}
	while (cause := root.__cause__ or root.__context__) is not None and id(cause) not in seen:
		root = cause
		seen.add(id(root))
	if root is not e and str(root) and str(root) not in text:
		text += f' ({type(root).__name__}: {root})'
	return text
