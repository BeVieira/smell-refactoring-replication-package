	def _build(self) -> None:
		model, settings = resolve_model(self.llm)  # raises here, before any browser: missing key or extra
		self._model = model
		self._model_name = getattr(model, 'model_name', str(model))
		system = getattr(model, 'system', None)  # 'anthropic', 'google-gla', ...: prices are looked up per provider
		base_url = str(getattr(model, 'base_url', '') or '')
		if system == 'openai' and base_url and urlparse(base_url).hostname != 'api.openai.com':
			# ChatOpenAI(base_url=...) to DeepSeek, OpenRouter, xAI: the price is the provider's at that URL, not OpenAI's
			with contextlib.suppress(Exception):  # a backend genai-prices does not know: no price, cost_usd None
				system = calc_price(RequestUsage(), model_ref=self._model_name, provider_api_url=base_url).provider.id
		self._model_ref = f'{system}:{self._model_name}' if system and ':' not in self._model_name else self._model_name
		self._gateway = gateway_llm(model)  # any form: ChatBrowserUse, ChatOpenAI(base_url=gateway), pydantic_model()
		if self._gateway:  # cost is only what the gateway charged (charge_usd), never a retail estimate
			self._model_ref = f'browser-use:{self._model_name}'
		self._provider = getattr(self.llm, 'provider', None) or getattr(model, 'system', '')
		self._search = self._web_search()
		if self.reasoning is not None and not reasoning_supported(model):
			logger.warning(
				f'reasoning={self.reasoning!r} is ignored: {self._model_name} gets no reasoning setting. For an '
				'OpenAI-compatible server pass ChatOpenAI(..., reasoning_effort=...) instead.'
			)
		self._agent = build_agent(
			model,
			output_type=self.output_model_schema,
			reasoning_effort=self.reasoning,
			instructions='\n'.join(
				filter(
					None,
					[
						f'{CLOUD_PROMPT} {CAPTCHA_PROMPT if self.browser.captcha_solver else NO_CAPTCHA_PROMPT}'
						if self.browser.use_cloud
						else LOCAL_PROMPT
						if self._launched()
						else '',
						SEARCH_PROMPT if self._search else '',  # off: the default prompt stays byte-identical
						self.browser.domains.prompt(
							browser_blocks=not self.browser._attached()
						),  # '' without restrictions: the default prompt stays byte-identical
						redact(self.extend_system_message, self.sensitive_data),
					],
				)
			),
			max_context_chars=self.max_context_chars,
			mode=self.mode,
			tools=self.tools.functions if self.tools else (),
			model_settings=settings,
		)
