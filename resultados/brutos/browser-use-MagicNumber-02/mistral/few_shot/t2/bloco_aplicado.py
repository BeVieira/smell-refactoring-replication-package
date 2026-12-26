	MAX_CUSTOM_TOOLS = 50

	def _config(self, max_steps: int, timeout: float) -> dict[str, Any]:
	    from browser_use.telemetry.stats import cdp_category, host, is_internal, provider_name

	    schema = self.output_model_schema
	    fields = getattr(schema, 'model_fields', None)
	    secrets = scoped_secrets(self.sensitive_data)
	    browser = self.browser
	    mode = browser.kind  # cloud | chromium | chrome | cdp
	    kind = model_kind(self._model)
	    system = str(getattr(self._model, 'system', '') or '')
	    window = getattr(self._model, 'context_window', None)
	    exe = Path(str(browser.executable_path)).name.lower() if browser.executable_path else None

	    custom_tools = sorted(t.name for t in self.tools.functions) if self.tools else []
	    custom_tools = custom_tools[:MAX_CUSTOM_TOOLS]

	    return {
	        # ... (the rest of the code remains the same)
	        'custom_tools': custom_tools,
	        # ... (the rest of the code remains the same)
	    }
