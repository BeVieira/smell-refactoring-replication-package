def _get_llm_kwargs_part(provider: str, config: dict) -> dict[str, Any]:
    kwargs = {}

    if provider == "google":
        kwargs["thinking_level"] = config.get("google_thinking_level")
    elif provider in REASONING_EFFORT_PROVIDERS:
        kwargs["reasoning_effort"] = config.get("openai_reasoning_effort")
    elif provider == "anthropic":
        kwargs["effort"] = config.get("anthropic_effort")

    temperature = config.get("temperature")
    if temperature is not None and temperature != "":
        kwargs["temperature"] = float(temperature)

    max_retries = config.get("llm_max_retries")
    if max_retries is not None and max_retries != "":
        kwargs["max_retries"] = _coerce_max_retries(max_retries)

    max_tokens = config.get("max_tokens")
    if max_tokens is not None and max_tokens != "":
        key = "max_output_tokens" if provider == "google" else "max_tokens"
        kwargs[key] = _coerce_max_tokens(max_tokens)

    return kwargs

def build_llm_kwargs(config: dict) -> dict[str, Any]:
    provider = config.get("llm_provider", "").lower()
    return _get_llm_kwargs_part(provider, config)
