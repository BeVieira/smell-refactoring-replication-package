def build_llm_kwargs(config: dict) -> dict[str, Any]:
    kwargs = {}

    provider = config.get("llm_provider", "").lower()
    _set_kwargs_if_provider(kwargs, provider, "thinking_level", "google")
    _set_kwargs_if_provider(kwargs, provider, "reasoning_effort", REASONING_EFFORT_PROVIDERS)
    _set_kwargs_if_provider(kwargs, provider, "effort", "anthropic")

    _set_kwargs_if_set(kwargs, "temperature")
    _set_kwargs_if_set(kwargs, "llm_max_retries")
    _set_kwargs_if_set(kwargs, "max_tokens")

    def _set_kwargs_if_provider(kwargs, provider, key, provider_value=None):
        if provider == provider_value:
            kwargs[key] = config.get(key)

    def _set_kwargs_if_set(kwargs, key):
        value = config.get(key)
        if value is not None and value != "":
            kwargs[key] = value
