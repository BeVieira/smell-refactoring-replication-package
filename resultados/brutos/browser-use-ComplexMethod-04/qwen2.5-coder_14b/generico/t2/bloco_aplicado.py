	import contextlib
	from urllib.parse import urlparse

	def _build(self) -> None:
	    model, settings = resolve_model(self.llm)
	    self._model = model
	    self._model_name = getattr(model, 'model_name', str(model))
	    system = getattr(model, 'system', None)
	    base_url = str(getattr(model, 'base_url', '') or '')

	    if system == 'openai' and base_url and urlparse(base_url).hostname != 'api.openai.com':
	        with contextlib.suppress(Exception):
	            system = self._calculate_system(base_url)

	    self._model_ref = self._construct_model_ref(system)
	    self._gateway = gateway_llm(model)

	    if self._gateway:
	        self._model_ref = f'browser-use:{self._model_name}'

	    self._provider = self._determine_provider()
	    self._search = self._web_search()

	    if self.reasoning is not None and not reasoning_supported(model):
	        self._log_reasoning_warning()

	    alias = self._is_alias()
	    reasoning_effort = self._determine_reasoning_effort(alias)

	    instructions = self._construct_instructions(alias)

	    self._agent = self._build_agent(
	        model,
	        reasoning_effort=reasoning_effort,
	        instructions=instructions,
	        max_context_chars=self.max_context_chars,
	        mode=self.mode,
	        tools=self.tools.functions if self.tools else (),
	        model_settings=settings,
	    )

	def _calculate_system(self, base_url: str) -> str:
	    return calc_price(RequestUsage(), model_ref=self._model_name, provider_api_url=base_url).provider.id

	def _construct_model_ref(self, system: str) -> str:
	    return f'{system}:{self._model_name}' if system and ':' not in self._model_name else self._model_name

	def _determine_provider(self) -> str:
	    return getattr(self.llm, 'provider', None) or getattr(self._model, 'system', '')

	def _log_reasoning_warning(self) -> None:
	    logger.warning(
	        f'reasoning={self.reasoning!r} is ignored: {self._model_name} gets no reasoning setting. For an '
	        'OpenAI-compatible server pass ChatOpenAI(..., reasoning_effort=...) instead.'
	    )

	def _is_alias(self) -> bool:
	    return bool(self._gateway and self._gateway.model.startswith('bu-'))

	def _determine_reasoning_effort(self, alias: bool) -> str:
	    return self.reasoning or (None if alias else 'medium')

	def _construct_instructions(self, alias: bool) -> str:
	    return '\n'.join(
	        filter(
	            None,
	            [
	                f'{CLOUD_PROMPT} {CAPTCHA_PROMPT if self.browser.captcha_solver else NO_CAPTCHA_PROMPT}'
	                if self.browser.use_cloud
	                else LOCAL_PROMPT
	                if self._launched()
	                else '',
	                SEARCH_PROMPT if self._search else '',
	                self.browser.domains.prompt(browser_blocks=not self.browser._attached()),
	                redact(self.extend_system_message, self.sensitive_data),
	            ],
	        )
	    )

	def _build_agent(
	    self,
	    model,
	    output_type,
	    reasoning_effort,
	    instructions,
	    max_context_chars,
	    mode,
	    tools,
	    model_settings,
	) -> None:
	    return build_agent(
	        model,
	        output_type=output_type,
	        reasoning_effort=reasoning_effort,
	        instructions=instructions,
	        max_context_chars=max_context_chars,
	        mode=mode,
	        tools=tools,
	        model_settings=model_settings,
	    )
