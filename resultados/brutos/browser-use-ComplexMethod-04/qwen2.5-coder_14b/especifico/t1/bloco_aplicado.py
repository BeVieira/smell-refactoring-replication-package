	def _build(self) -> None:
	    model, settings = resolve_model(self.llm)  # raises here, before any browser: missing key or extra
	    self._model = model
	    self._model_name = getattr(model, 'model_name', str(model))
	    system = self._determine_system(model)
	    base_url = self._get_base_url(model)
	    system = self._update_system(system, base_url, model)
	    self._model_ref = self._create_model_ref(system, self._model_name)
	    self._gateway = gateway_llm(model)  # any form: ChatBrowserUse, ChatOpenAI(base_url=gateway), pydantic_model()
	    self._update_model_ref_based_on_gateway()
	    self._provider = self._get_provider()
	    self._search = self._web_search()
	    self._handle_reasoning(model)
	    alias = self._is_alias()
	    self._agent = self._build_agent(model, alias)

	def _determine_system(self, model):
	    return getattr(model, 'system', None)  # 'anthropic', 'google-gla', ...: prices are looked up per provider

	def _get_base_url(self, model):
	    return str(getattr(model, 'base_url', '') or '')

	def _update_system(self, system, base_url, model):
	    if system == 'openai' and base_url and urlparse(base_url).hostname != 'api.openai.com':
	        # ChatOpenAI(base_url=...) to DeepSeek, OpenRouter, xAI: the price is the provider's at that URL, not OpenAI's
	        with contextlib.suppress(Exception):  # a backend genai-prices does not know: no price, cost_usd None
	            system = calc_price(RequestUsage(), model_ref=self._model_name, provider_api_url=base_url).provider.id
	    return system

	def _create_model_ref(self, system, model_name):
	    return f'{system}:{model_name}' if system and ':' not in model_name else model_name

	def _update_model_ref_based_on_gateway(self):
	    if self._gateway:  # cost is only what the gateway charged (charge_usd), never a retail estimate
	        self._model_ref = f'browser-use:{self._model_name}'

	def _get_provider(self):
	    return getattr(self.llm, 'provider', None) or getattr(self._model, 'system', '')

	def _handle_reasoning(self, model):
	    if self.reasoning is not None and not reasoning_supported(model):
	        logger.warning(
	            f'reasoning={self.reasoning!r} is ignored: {self._model_name} gets no reasoning setting. For an '
	            'OpenAI-compatible server pass ChatOpenAI(..., reasoning_effort=...) instead.'
	        )

	def _is_alias(self):
	    return bool(self._gateway and self._gateway.model.startswith('bu-'))

	def _build_agent(self, model, alias):
	    return build_agent(
	        model,
	        output_type=self.output_model_schema,
	        reasoning_effort=self.reasoning or (None if alias else 'medium'),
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
