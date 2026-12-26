	from typing import Dict, List, Any, Optional
	from browser_use.telemetry.stats import cdp_category, host, is_internal, provider_name

	def _config(self, max_steps: int, timeout: float) -> Dict[str, Any]:
	    schema = self.output_model_schema
	    fields = getattr(schema, 'model_fields', None)
	    secrets = scoped_secrets(self.sensitive_data)
	    browser = self.browser
	    mode = browser.kind
	    kind = model_kind(self._model)
	    system = str(getattr(self._model, 'system', '') or '')
	    window = getattr(self._model, 'context_window', None)
	    exe = Path(str(browser.executable_path)).name.lower() if browser.executable_path else None

	    def _browser_exe() -> str:
	        if exe is None:
	            return 'other'
	        if 'edge' in exe:
	            return 'edge'
	        if 'chromium' in exe:
	            return 'chromium'
	        if 'chrome' in exe:
	            return 'chrome'
	        return 'other'

	    return {
	        # ... (the rest of the code remains the same)
	        'browser_exe': _browser_exe(),
	        # ... (the rest of the code remains the same)
	    }
