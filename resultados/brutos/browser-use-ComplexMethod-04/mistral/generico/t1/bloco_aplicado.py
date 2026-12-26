	from typing import Any, Optional
	import contextlib
	from urllib.parse import urlparse
	from warnings import warn

	def _build(self) -> None:
	    model, settings = resolve_model(self.llm)
	    self._model = model
	    self._model_name = self._get_model_name(model)
	    system = self._get_system(model)
	    base_url = self._get_base_url(model)
	    if system and base_url and urlparse(base_url).hostname != 'api.openai.com':
	        try:
	            system = calc_price(RequestUsage(), model_ref=self._model_name, provider_api_url=base_url).provider.id
	        except Exception:
	            pass
	    self._model_ref = self._get_model_ref(system, self._model_name)
	    self._gateway = gateway_llm(model)
	    if self._gateway:
	        self._model_ref = f'browser-use:{self._model_name}'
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

	def _get_model_name(self, model: Any) -> str:
	    return getattr(model, 'model_name', str(model))

	def _get_system(self, model: Any) -> Optional[str]:
	    return getattr(model, 'system', None)

	def _get_base_url(self, model: Any) -> Optional[str]:
	    return str(getattr(model, 'base_url', '') or '')

	def _get_model_ref(self, system: Optional[str], model_name: str) -> str:
	    return f'{system}:{model_name}' if system and ':' not in model_name else model_name

	def _get_reasoning_effort(self, gateway: Any) -> Optional[str]:
	    return bool(gateway and gateway.model.startswith('bu-')) and 'medium' or None

	def _get_instructions(self, model: Any) -> str:
	    return '\n'.join(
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
	    )
