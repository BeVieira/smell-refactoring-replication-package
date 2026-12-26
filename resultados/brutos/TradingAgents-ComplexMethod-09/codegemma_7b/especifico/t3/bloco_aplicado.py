def build_llm_kwargs(config: dict) -> dict[str, Any]:
    """Keyword arguments for `create_llm_client` from a TradingAgents config."""

    kwargs = {}

    def set_kwargs(key):
        value = config.get(key)
        if value:
            kwargs[key] = value

    set_kwargs("thinking_level")
    set_kwargs("reasoning_effort")
    set_kwargs("effort")

    temperature = config.get("temperature")
    if temperature is not None and temperature != "":
        kwargs["temperature"] = float(temperature)

    max_retries = config.get("llm_max_retries")
    if max_retries is not None and max_retries != "":
        kwargs["max_retries"] = _coerce_max_retries(max_retries)

    max_tokens = config.get("max_tokens")
    if max_tokens is not None and max_tokens != "":
        kwargs["max_output_tokens"] = _coerce_max_tokens(max_tokens)

    return kwargs
