	from typing import Dict, List, Any, Optional
	from pathlib import Path
	from browser_use.telemetry.stats import cdp_category, host, is_internal, provider_name

	class ConfigHelper:
	    @staticmethod
	    def _config(
	        max_steps: int,
	        timeout: float,
	        output_model_schema: Any,
	        sensitive_data: Any,
	        browser: Any,
	        tools: Any,
	        _model: Any,
	        _model_name: Any,
	        _provider: Any,
	        _custom_workspace: Any,
	        _gateway: Any,
	        _sync: Any,
	    ) -> Dict[str, Any]:

	        fields = getattr(output_model_schema, 'model_fields', None)
	        secrets = ConfigHelper._scoped_secrets(sensitive_data)
	        mode = browser.kind
	        kind = ConfigHelper._model_kind(_model)
	        system = str(getattr(_model, 'system', '') or '')
	        window = getattr(_model, 'context_window', None)
	        exe = Path(str(browser.executable_path)).name.lower() if browser.executable_path else None

	        return {
	            # ... (the rest of the original code)

	            'browser_exe': None
	            if exe is None
	            else 'edge'
	            if 'edge' in exe
	            else 'chromium'
	            if 'chromium' in exe
	            else 'chrome'
	            if 'chrome' in exe
	            else 'other',
	            'allowed_domains_n': len(browser.domains.allowed),
	            'prohibited_domains_n': len(browser.domains.prohibited),
	            'block_ip_addresses': bool(browser.domains.block_ips),
	            'gateway': _gateway is not None,
	            'model_api': kind
	            if kind != 'other'
	            else 'anthropic'
	            if system == 'anthropic'
	            else 'google'
	            if system.startswith('google')
	            else 'other',
	            'compaction_mode': 'server' if kind == 'responses' else 'client',
	            'context_window': window if isinstance(window, int) and not isinstance(window, bool) else None,
	            'sync': _sync,
	        }

	    @staticmethod
	    def _scoped_secrets(sensitive_data: Any) -> List[tuple[str, str, Optional[str]]]:
	        # Implement the scoped_secrets function here
	        pass

	    @staticmethod
	    def _model_kind(model: Any) -> str:
	        # Implement the model_kind function here
	        pass

	    @staticmethod
	    def _model_id(model_name: Any) -> str:
	        # Implement the model_id function here
	        pass
