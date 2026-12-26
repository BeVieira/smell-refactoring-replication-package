def _get_llm_kwargs_part(config: dict) -> dict[str, Any]:
    kwargs = {}

    provider = config.get("llm_provider", "").lower()
    kwargs["temperature"] = config.get("temperature")
    kwargs["max_retries"] = config.get("llm_max_retries")

    if provider == "google":
        kwargs["thinking_level"] = config.get("google_thinking_level")
        kwargs["max_output_tokens"] = _coerce_max_tokens(config.get("max_tokens"))
    elif provider in REASONING_EFFORT_PROVIDERS:
        kwargs["reasoning_effort"] = config.get("openai_reasoning_effort")
    elif provider == "anthropic":
        kwargs["effort"] = config.get("anthropic_effort")
        kwargs["max_tokens"] = _coerce_max_tokens(config.get("max_tokens"))

    return kwargs

def build_llm_kwargs(config: dict) -> dict[str, Any]:
    return _get_llm_kwargs_part(config)
