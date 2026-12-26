def build_llm_kwargs(config: dict) -> dict[str, Any]:
    """Keyword arguments for `create_llm_client` from a TradingAgents config."""

    kwargs = {}

    def set_kwargs(provider, key):
        value = config.get(key)
        if value:
            kwargs[key] = value

    set_kwargs("google", "thinking_level")
    set_kwargs("openai", "reasoning_effort")
    set_kwargs("anthropic", "effort")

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
