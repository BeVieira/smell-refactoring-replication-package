	def _build(self) -> None:
	    model, settings = resolve_model(self.llm)
	    self._model = model
	    self._model_name = self._get_model_name(model)

	    system = self._get_system(model)
	    base_url = self._get_base_url(model)

	    self._model_ref = self._get_model_ref(self._get_system_and_price(system, base_url), self._model_name)
	    self._gateway = gateway_llm(model)
	    self._provider = self._get_provider(self.llm, model)
	    self._search = self._web_search()

	    if self.reasoning is not None and not reasoning_supported(model):
	        warn(
	            f'reasoning={self.reasoning!r} is ignored: {self._model_name} gets no reasoning setting. For an '
	            'OpenAI-compatible server pass ChatOpenAI(..., reasoning_effort=...) instead.'
	        )

	    self._agent = build_agent(
	        model,
	        output_type=self.output_model_schema,
	        reasoning_effort=self._get_reasoning_effort(self._gateway),
	        instructions=self._get_instructions(model),
	        max_context_chars=self.max_context_chars,
	        mode=self.mode,
	        tools=self.tools.functions if self.tools else (),
	        model_settings=settings,
	    )

	def _get_system_and_price(self, system: Optional[str], base_url: Optional[str]) -> Optional[str]:
	    if system and base_url and urlparse(base_url).hostname != 'api.openai.com':
	        try:
	            system = calc_price(RequestUsage(), model_ref=self._model_name, provider_api_url=base_url).provider.id
	        except Exception:
	            pass
	    return system
