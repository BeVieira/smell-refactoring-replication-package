	from typing import Dict, Any, List, Optional
	from pathlib import Path
	from browser_use.telemetry.stats import cdp_category, host, is_internal, provider_name

	class ModelConfig:
	    def _config(self, max_steps: int, timeout: float) -> Dict[str, Any]:
	        schema = self.output_model_schema
	        fields = getattr(schema, 'model_fields', None)
	        secrets = scoped_secrets(self.sensitive_data)
	        browser = self.browser
	        mode = browser.kind  # cloud | chromium | chrome | cdp
	        kind = model_kind(self._model)
	        system = str(getattr(self._model, 'system', '') or '')
	        window = getattr(self._model, 'context_window', None)
	        exe = Path(str(browser.executable_path)).name.lower() if browser.executable_path else None

	        def _browser_exe() -> Optional[str]:
	            if exe is None:
	                return None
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
	            # ...
	        }
