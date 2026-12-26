	def _build(self) -> None:
	    model, settings = resolve_model(self.llm)
	    self._model = model
	    self._model_name = getattr(model, 'model_name', str(model))
	    system = getattr(model, 'system', None)
	    base_url = str(getattr(model, 'base_url', ''))

	    def _get_system():
	        if system == 'openai' and base_url and urlparse(base_url).hostname != 'api.openai.com':
	            try:
	                return calc_price(RequestUsage(), model_ref=self._model_name, provider_api_url=base_url).provider.id
	            except Exception:
	                return None
	        return system

	    system = _get_system()
	    self._model_ref = f'{system}:{self._model_name}' if system and ':' not in self._model_name else self._model_name
	    self._gateway = gateway_llm(model)

	    def _has_gateway_cost():
	        return bool(self._gateway)

	    if _has_gateway_cost():
	        self._model_ref = f'browser-use:{self._model_name}'

	    self._provider = getattr(self.llm, 'provider', None) or getattr(model, 'system', '')
	    self._search = self._web_search()

	    def _supports_reasoning():
	        return reasoning_supported(model)

	    if self.reasoning is not None and not _supports_reasoning():
	        logger.warning(
	            f'reasoning={self.reasoning!r} is ignored: {self._model_name} gets no reasoning setting. For an '
	            'OpenAI-compatible server pass ChatOpenAI(..., reasoning_effort=...) instead.'
	        )

	    alias = bool(_has_gateway_cost() and self._gateway.model.startswith('bu-'))

	    def _build_agent():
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

	    self._agent = _build_agent()
