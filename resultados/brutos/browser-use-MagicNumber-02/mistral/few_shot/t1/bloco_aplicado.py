	MAX_STEPS_KEY = 'max_steps'
	TIMEOUT_KEY = 'timeout_s'
	CDP_URL_KEY = 'cdp_url'
	MODEL_API_OTHER_ANTHROPIC = 'anthropic'
	MODEL_API_OTHER_GOOGLE = 'google'
	MODEL_API_RESPONSES = 'responses'
	MODEL_API_OTHER = 'other'
	COMPACTION_MODE_SERVER = 'server'
	COMPACTION_MODE_CLIENT = 'client'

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
		return {
			MAX_STEPS_KEY: max_steps,
			TIMEOUT_KEY: timeout,
			'model': model_id(self._model_name),
			'model_provider': provider_name(self._provider),
			'reasoning': self.reasoning,
			'mode': self.mode,
			MODEL_API_KEY: model_api(kind),
			'compaction_mode': compaction_mode(kind),
			'context_window': context_window(window),
			'structured_output': schema is not str,
			'output_schema_fields': len(fields) if isinstance(fields, dict) else None,
			'custom_tools': sorted(t.name for t in self.tools.functions)[:50] if self.tools else [],
			'sensitive_data_count': len({n for n, _, _ in secrets}),
			'sensitive_data_domain_scoped': sum(d is not None for _, _, d in secrets),
			'extend_system_message': bool(self.extend_system_message),
			'custom_workspace': self._custom_workspace,
			'task_chars': len(self.task),
			'browser_mode': mode,
			'cdp_url': cdp_url(cdp_category(host(browser.cdp_url))) if mode == 'cdp' else None,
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
			'browser_exe': browser_exe(exe),
			'allowed_domains_n': len(browser.domains.allowed),
			'prohibited_domains_n': len(browser.domains.prohibited),
			'block_ip_addresses': bool(browser.domains.block_ips),
			'gateway': self._gateway is not None,
		}

	def browser_exe(exe: str) -> str:
		return 'edge' if 'edge' in exe else 'chromium' if 'chromium' in exe else 'chrome' if 'chrome' in exe else 'other'

	def model_api(kind: str) -> str:
		return MODEL_API_RESPONSES if kind == 'responses' else MODEL_API_OTHER

	def compaction_mode(kind: str) -> str:
		return COMPACTION_MODE_SERVER if kind == 'responses' else COMPACTION_MODE_CLIENT

	def context_window(window: Any) -> Any:
		return window if isinstance(window, int) and not isinstance(window, bool) else None

	def cdp_url(category: str) -> str:
		return category.url if category else None

	def model_kind(model: Any) -> str:
		system = str(getattr(model, 'system', '') or '')
		return 'other' if system == '' else system

	def model_id(name: str) -> str:
		return name.replace(' ', '_')
