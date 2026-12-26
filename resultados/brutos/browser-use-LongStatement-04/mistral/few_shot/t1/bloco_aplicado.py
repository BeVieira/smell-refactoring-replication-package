	def _config(self, max_steps: int, timeout: float) -> dict[str, Any]:
	    from browser_use.telemetry.stats import cdp_category, host, is_internal, provider_name

	    browser = self.browser
	    mode = browser.kind
	    kind = model_kind(self._model)
	    system = str(getattr(self._model, 'system', '') or '')
	    window = getattr(self._model, 'context_window', None)
	    exe = Path(str(browser.executable_path)).name.lower() if browser.executable_path else None

	    schema = self.output_model_schema
	    fields = getattr(schema, 'model_fields', None)
	    secrets = scoped_secrets(self.sensitive_data)

	    return {
	        # ... (the rest of the code remains the same)
	    }

	def model_kind(model):
	    if model is None:
	        return 'other'
	    system = str(getattr(model, 'system', '') or '')
	    if system == 'anthropic':
	        return 'anthropic'
	    if system.startswith('google'):
	        return 'google'
	    return 'other'

	def scoped_secrets(secrets):
	    secrets_list = []
	    for name, value, scope in secrets:
	        secrets_list.append((name, value, scope))
	    return secrets_list
