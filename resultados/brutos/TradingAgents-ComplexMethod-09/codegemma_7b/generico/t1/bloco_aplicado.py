def build_llm_kwargs(config: dict) -> dict[str, Any]:
    """Keyword arguments for `create_llm_client` from a TradingAgents config."""

    provider = config.get("llm_provider", "").lower()

    kwargs = {
        "thinking_level": config.get("google_thinking_level"),
        "reasoning_effort": config.get("openai_reasoning_effort"),
        "effort": config.get("anthropic_effort"),
        "temperature": float(config.get("temperature", "")) if config.get("temperature") else None,
        "max_retries": _coerce_max_retries(config.get("llm_max_retries", "")),
        "max_tokens": _coerce_max_tokens(config.get("max_tokens", "")),
    }

    return {k: v for k, v in kwargs.items() if v is not None}
