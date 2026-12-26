def build_llm_kwargs(config: dict) -> dict[str, Any]:
    """Keyword arguments for ``create_llm_client`` from a TradingAgents config."""
    kwargs = {}
    provider = config.get("llm_provider", "").lower()

    if provider == "google":
        _add_google_kwargs(config, kwargs)
    elif provider in REASONING_EFFORT_PROVIDERS:
        _add_openai_kwargs(config, kwargs)
    elif provider == "anthropic":
        _add_anthropic_kwargs(config, kwargs)

    _add_cross_provider_kwargs(config, kwargs, provider)

    return kwargs

def _add_google_kwargs(config: dict, kwargs: dict):
    thinking_level = config.get("google_thinking_level")
    if thinking_level:
        kwargs["thinking_level"] = thinking_level

def _add_openai_kwargs(config: dict, kwargs: dict):
    reasoning_effort = config.get("openai_reasoning_effort")
    if reasoning_effort:
        kwargs["reasoning_effort"] = reasoning_effort

def _add_anthropic_kwargs(config: dict, kwargs: dict):
    effort = config.get("anthropic_effort")
    if effort:
        kwargs["effort"] = effort

def _add_cross_provider_kwargs(config: dict, kwargs: dict, provider: str):
    _add_temperature(config, kwargs)
    _add_max_retries(config, kwargs)
    _add_max_tokens(config, kwargs, provider)

def _add_temperature(config: dict, kwargs: dict):
    temperature = config.get("temperature")
    if temperature is not None and temperature != "":
        kwargs["temperature"] = float(temperature)

def _add_max_retries(config: dict, kwargs: dict):
    max_retries = config.get("llm_max_retries")
    if max_retries is not None and max_retries != "":
        kwargs["max_retries"] = _coerce_max_retries(max_retries)

def _add_max_tokens(config: dict, kwargs: dict, provider: str):
    max_tokens = config.get("max_tokens")
    if max_tokens is not None and max_tokens != "":
        key = "max_output_tokens" if provider == "google" else "max_tokens"
        kwargs[key] = _coerce_max_tokens(max_tokens)
