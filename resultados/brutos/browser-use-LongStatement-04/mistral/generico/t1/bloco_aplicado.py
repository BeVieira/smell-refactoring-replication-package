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

	        fields = ConfigHelper._get_fields(output_model_schema)
	        secrets = ConfigHelper._get_secrets(sensitive_data)

	        mode = browser.kind
	        kind = ConfigHelper._get_kind(_model)
	        system = ConfigHelper._get_system(_model)
	        window = ConfigHelper._get_window(_model)
	        exe = ConfigHelper._get_exe(browser)

	        return {
	            **ConfigHelper._common_fields(
	                max_steps, timeout, output_model_schema, fields, tools, _model, _model_name, _provider, _custom_workspace, _gateway, _sync
	            ),
	            **ConfigHelper._browser_fields(browser, mode, kind, system, window, exe),
	        }

	    @staticmethod
	    def _get_fields(schema: Any) -> Optional[Dict[str, Any]]:
	        return getattr(schema, 'model_fields', None) if isinstance(schema, dict) else None

	    @staticmethod
	    def _get_secrets(sensitive_data: Any) -> List[tuple[str, Any, Any]]:
	        return scoped_secrets(sensitive_data)

	    @staticmethod
	    def _get_kind(_model: Any) -> str:
	        return model_kind(_model)

	    @staticmethod
	    def _get_system(_model: Any) -> str:
	        return str(getattr(_model, 'system', '')) or ''

	    @staticmethod
	    def _get_window(_model: Any) -> Optional[int]:
	        return getattr(_model, 'context_window', None)

	    @staticmethod
	    def _get_exe(browser: Any) -> Optional[str]:
	        return Path(str(browser.executable_path)).name.lower() if browser.executable_path else None

	    @staticmethod
	    def _common_fields(
	        max_steps: int,
	        timeout: float,
	        output_model_schema: Any,
	        fields: Optional[Dict[str, Any]],
	        tools: Any,
	        _model: Any,
	        _model_name: Any,
	        _provider: Any,
	        _custom_workspace: Any,
	        _gateway: Any,
	        _sync: Any,
	    ) -> Dict[str, Any]:
	        return {
	            'model': model_id(_model_name),
	            'model_provider': provider_name(_provider),
	            'reasoning': '',
	            'mode': '',
	            'max_steps': max_steps,
	            'timeout_s': timeout,
	            'structured_output': schema is not str,
	            'output_schema_fields': len(fields) if fields else None,
	            'custom_tools': sorted(t.name for t in tools.functions)[:50] if tools else [],
	            'sensitive_data_count': len({n for n, _, _ in secrets}),
	            'sensitive_data_domain_scoped': sum(d is not None for _, _, d in secrets),
	            'extend_system_message': bool(_gateway),
	            'custom_workspace': _custom_workspace,
	            'task_chars': len(_model.task),
	            'web_search': '',
	            'use_vision': '',
	            'highlight_actions': '',
	            'judge': '',
	            'judge_context': False,
	            'max_context_chars_set': False,
	            'captcha_solver': None,
	            'headless': False,
	            'chrome_profile': False,
	            'user_data_dir': False,
	            'browser_exe': None,
	            'allowed_domains_n': 0,
	            'prohibited_domains_n': 0,
	            'block_ip_addresses': False,
	            'gateway': bool(_gateway),
	            'model_api': 'other',
	            'compaction_mode': 'server',
	            'context_window': None,
	            'sync': _sync,
	        }

	    @staticmethod
	    def _browser_fields(
	        browser: Any,
	        mode: str,
	        kind: str,
	        system: str,
	        window: Optional[int],
	        exe: Optional[str],
	    ) -> Dict[str, Any]:
	        return {
	            'mode': mode,
	            'browser_mode': mode,
	            'cdp_url': cdp_category(host(browser.cdp_url)) if mode == 'cdp' else None,
	            'keep_alive': browser.keep_alive,
	            'cloud_profile': bool(browser.use_cloud and browser.profile),
	            'cloud_proxy_country': browser.proxy if browser.use_cloud else None,
	            'cloud_timeout_min': browser.timeout if browser.use_cloud else None,
	            'live_view': bool(browser.live_view),
	            'domain_restrictions': bool(browser.domains),
	            'is_internal': is_internal(),
	            'web_search': '',
	            'use_vision': '',
	            'highlight_actions': '',
	            'judge': '',
	            'judge_context': False,
	            'max_context_chars_is': False,
	            'captcha_solver': browser.captcha_solver if browser.use_cloud else None,
	            'headless': browser.headless,
	            'chrome_profile': bool(browser.chrome_profile),
	            'user_data_dir': bool(browser.user_data_dir),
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
	        }
