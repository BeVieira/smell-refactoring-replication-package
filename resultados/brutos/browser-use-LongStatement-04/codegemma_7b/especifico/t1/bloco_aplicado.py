	def _config(self, max_steps: int, timeout: float) -> dict[str, Any]:
	    """The run's configuration fields: counts, bools, enums and names, never values or paths."""

	    schema = self.output_model_schema
	    fields = getattr(schema, 'model_fields', None)
	    secrets = scoped_secrets(self.sensitive_data)
	    browser = self.browser
	    mode = browser.kind  # cloud | chromium | chrome | cdp

	    return {
	        'model': model_id(self._model_name),
	        'model_provider': provider_name(self._provider),
	        'reasoning': self.reasoning,
	        'mode': self.mode,
	        'max_steps': max_steps,
	        'timeout_s': timeout,
	        'structured_output': schema is not str,
	        'output_schema_fields': len(fields) if isinstance(fields, dict) else None,
	        'custom_tools': sorted(t.name for t in self.tools.functions)[:50] if self.tools else [],
	        'sensitive_data_count': len({n for n, _, _ in secrets}),
	        'sensitive_data_domain_scoped': sum(d is not None for _, _, d in secrets),
	        'extend_system_message': bool(self.extend_system_message),
	        'custom_workspace': self._custom_workspace,
	        'task_chars': len(self.task),
	        'browser_mode': mode,
	        'cdp_url': cdp_category(host(browser.cdp_url)) if mode == 'cdp' else None,
	        'keep_alive': browser.keep_alive,
	        'cloud_profile': bool(browser.use_cloud and browser.profile),
	        'cloud_proxy_country': browser.proxy if browser.use_cloud else None,
	        'cloud_timeout_min': browser.timeout if browser.use_cloud else None,
	        'live_view': bool(browser.live_view),
	        'domain_restrictions': bool(browser.domains),
	        'is_internal': is_internal(),
	        'web_search': self.web_search,
	        'use_vision': self.use_vision,
	        'highlight_actions': self.highlight_actions,
	        'judge': self.judge,
	        'judge_context': self.judge_context is not None,
	        'max_context_chars_set': self.max_context_chars is not None,
	        'captcha_solver': browser.captcha_solver if browser.use_cloud else None,
	        'headless': browser.headless,
	        'chrome_profile': bool(browser.chrome_profile),
	        'user_data_dir': bool(browser.user_data_dir),
	        'browser_exe': self._get_browser_exe(browser.executable_path),
	        'allowed_domains_n': len(browser.domains.allowed),
	        'prohibited_domains_n': len(browser.domains.prohibited),
	        'block_ip_addresses': bool(browser.domains.block_ips),
	        'gateway': self._gateway is not None,
	        'model_api': self._get_model_api(model_kind(self._model), self._model.system),
	        'compaction_mode': 'server' if self._model.kind == 'responses' else 'client',
	        'context_window': self._get_context_window(browser.context_window),
	        'sync': self._sync,
	    }

	def _get_browser_exe(executable_path):
	    exe = Path(str(executable_path)).name.lower() if executable_path else None
	    if exe is None:
	        return None
	    elif 'edge' in exe:
	        return 'edge'
	    elif 'chromium' in exe:
	        return 'chromium'
	    elif 'chrome' in exe:
	        return 'chrome'
	    else:
	        return 'other'

	def _get_model_api(kind, system):
	    if kind != 'other':
	        return kind
	    elif system == 'anthropic':
	        return 'anthropic'
	    elif system.startswith('google'):
	        return 'google'
	    else:
	        return 'other'

	def _get_context_window(context_window):
	    if isinstance(context_window, int) and not isinstance(context_window, bool):
	        return context_window
	    else:
	        return None
