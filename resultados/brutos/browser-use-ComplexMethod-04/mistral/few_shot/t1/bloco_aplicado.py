	def _build(self) -> None:
	    model, settings = resolve_model(self.llm)
	    self._model = model
	    self._model_name = getattr(model, 'model_name', str(model))
	    system = getattr(model, 'system', None)
	    base_url = str(getattr(model, 'base_url', ''))

	    self._model_ref = self._set_model_ref(system, base_url)
	    self._gateway = gateway_llm(model)
	    self._provider = getattr(self.llm, 'provider', None) or getattr(model, 'system', '')
	    self._search = self._web_search()

	    self._agent = build_agent(
	        model,
	        output_type=self.output_model_schema,
	        reasoning_effort=self._get_reasoning_effort(),
	        instructions=self._get_instructions(),
	        max_context_chars=self.max_context_chars,
	        mode=self.mode,
	        tools=self.tools.functions if self.tools else (),
	        model_settings=settings,
	    )

	def _set_model_ref(self, system, base_url):
	    if system == 'openai' and base_url and urlparse(base_url).hostname != 'api.openai.com':
	        system = calc_price(RequestUsage(), model_ref=self._model_name, provider_api_url=base_url).provider.id
	    return f'{system}:{self._model_name}' if system and ':' not in self._model_name else self._model_name

	def _get_reasoning_effort(self):
	    alias = bool(self._gateway and self._gateway.model.startswith('bu-'))
	    return self.reasoning or (None if alias else 'medium')

	def _get_instructions(self):
	    instructions = []
	    if self.browser.use_cloud:
	        instructions.append(f'{CLOUD_PROMPT} {CAPTCHA_PROMPT if self.browser.captcha_solver else NO_CAPTCHA_PROMPT}')
	    if self._launched():
	        instructions.append(LOCAL_PROMPT)
	    if self._search:
	        instructions.append(SEARCH_PROMPT)
	    instructions.append(self.browser.domains.prompt(browser_blocks=not self.browser._attached()))
	    instructions.append(redact(self.extend_system_message, self.sensitive_data))
	    return instructions
