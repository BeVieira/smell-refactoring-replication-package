def build_llm_kwargs(config: dict) -> dict[str, Any]:
    """Keyword arguments for `create_llm_client` from a TradingAgents config."""

    def set_google_kwargs():
        thinking_level = config.get("google_thinking_level")
        if thinking_level:
            kwargs["thinking_level"] = thinking_level

    def set_openai_kwargs():
        reasoning_effort = config.get("openai_reasoning_effort")
        if reasoning_effort:
            kwargs["reasoning_effort"] = reasoning_effort

    def set_anthropic_kwargs():
        effort = config.get("anthropic_effort")
        if effort:
            kwargs["effort"] = effort

    kwargs = {}
    provider = config.get("llm_provider", "").lower()

    if provider == "google":
        set_google_kwargs()

    elif provider in REASONING_EFFORT_PROVIDERS:
        set_openai_kwargs()

    elif provider == "anthropic":
        set_anthropic_kwargs()

    # Sampling temperature is cross-provider: forward it whenever set.
    temperature = config.get("temperature")
    if temperature is not None and temperature != "":
        kwargs["temperature"] = float(temperature)

    # SDK retry budget is cross-provider. Forward it only when explicitly set
    # so each provider keeps its own default (usually 2) otherwise (#1091).
    max_retries = config.get("llm_max_retries")
    if max_retries is not None and max_retries != "":
        kwargs["max_retries"] = _coerce_max_retries(max_retries)

    # Output-token cap is cross-provider, but Gemini names it
    # `max_output_tokens`; forward under the right key when set (#1204).
    max_tokens = config.get("max_tokens")
    if max_tokens is not None and max_tokens != "":
        key = "max_output_tokens" if provider == "google" else "max_tokens"
        kwargs[key] = _coerce_max_tokens(max_tokens)

    return kwargs
