def described(e: BaseException) -> str:
	"""The run's error line."""
	text = f'{type(e).__name__}: {e}'
	if isinstance(e, ModelConnectionError):
		root = e
		while (cause := root.__cause__ or root.__context__) is not None:
			root = cause
		if root is not e and str(root) and str(root) not in text:
			text += f' ({type(root).__name__}: {root})'
	return text
