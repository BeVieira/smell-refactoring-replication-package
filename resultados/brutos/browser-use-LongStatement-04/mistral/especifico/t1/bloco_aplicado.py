	def _config(self, max_steps: int, timeout: float) -> dict[str, Any]:
	    from browser_use.telemetry.stats import cdp_category, host, is_internal, provider_name

	    schema = self.output_model_schema
	    fields = getattr(schema, 'model_fields', None)
	    secrets = scoped_secrets(self.sensitive_data)
	    browser = self.browser
	    mode = browser.kind
	    kind = model_kind(self._model)
	    system = str(getattr(self._model, 'system', '') or '')
	    window = getattr(self._model, 'context_window', None)
	    exe = Path(str(browser.executable_path)).name.lower() if browser.executable_path else None

	    browser_exe = _get_browser_exe(exe)

	    return {
	        # ... (the rest of the original code)

	        'browser_exe': browser_exe,
	        # ... (the rest of the original code)
	    }

	def _get_browser_exe(exe: str) -> str:
	    if exe is None:
	        return 'other'
	    if 'edge' in exe:
	        return 'edge'
	    if 'chromium' in exe:
	        return 'chromium'
	    if 'chrome' in exe:
	        return 'chrome'
	    return 'other'
