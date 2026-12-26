	def _config(self, max_steps: int, timeout: float) -> dict[str, Any]:
	    from browser_use.telemetry.stats import cdp_category, host, is_internal, provider_name

	    def model_kind(model):
	        return model.__class__.__name__

	    def model_id(model_name):
	        return model_name.__name__

	    def scoped_secrets(sensitive_data):
	        return [(n, d, None if d is None else d.scope) for n, d in sensitive_data]

	    schema = self.output_model_schema
	    fields = getattr(schema, 'model_fields', None)
	    secrets = scoped_secrets(self.sensitive_data)
	    browser = self.browser
	    mode = browser.kind  # cloud | chromium | chrome | cdp
	    kind = model_kind(self._model)
	    system = str(getattr(self._model, 'system', '') or '')
	    window = getattr(self._model, 'context_window', None)
	    exe = Path(str(browser.executable_path)).name.lower() if browser.executable_path else None

	    return {
	        # ... (the rest of the code remains the same)
	    }
