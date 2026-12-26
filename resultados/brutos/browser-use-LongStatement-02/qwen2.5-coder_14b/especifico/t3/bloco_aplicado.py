	def _validate_sensitive_data(sensitive_data):
	    if sensitive_data is not None and not isinstance(sensitive_data, dict):
	        raise TypeError(
	            "sensitive_data must be a dict: {'name': 'value'} or {'https://site.com': {'name': 'value'}}, "
	            f'not {type(sensitive_data).__name__}'
	        )

	def _log_short_sensitive_data(sensitive_data):
	    short = sorted({n for n, v, _ in scoped_secrets(sensitive_data) if 0 < len(v) < SHORT_SECRET})  # raises on non-str
	    if short:
	        warning_message = (
	            f'sensitive_data {", ".join(short)}: values under {SHORT_SECRET} characters are redacted only where they '
	            'stand alone, not inside longer words or numbers; a longer value is safer.'
	        )
	        logger.warning(warning_message)
