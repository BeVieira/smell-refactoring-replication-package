def build_llm_kwargs(config: dict) -> dict[str, Any]:
    """Keyword arguments for `create_llm_client` from a TradingAgents config."""

    def _get_value(key):
        return config.get(key)

    provider = _get_value("llm_provider").lower()

    kwargs = {}
    if provider == "google":
        kwargs["thinking_level"] = _get_value("google_thinking_level")
    elif provider in REASONING_EFFORT_PROVIDERS:
        kwargs["reasoning_effort"] = _get_value("openai_reasoning_effort")
    elif provider == "anthropic":
        kwargs["effort"] = _get_value("anthropic_effort")

    kwargs["temperature"] = float(_get_value("temperature") or "")
    kwargs["max_retries"] = _coerce_max_retries(_get_value("llm_max_retries") or "")
    kwargs["max_tokens"] = _coerce_max_tokens(_get_value("max_tokens") or "")

    return kwargs
