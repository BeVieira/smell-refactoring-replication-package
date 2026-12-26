def build_llm_kwargs(config: dict) -> dict[str, Any]:
    kwargs = {}
    provider = config.get("llm_provider", "").lower()

    if provider == "google":
        thinking_level = config.get("google_thinking_level")
        kwargs = {**kwargs, "thinking_level": thinking_level} if thinking_level else kwargs

    elif provider in REASONING_EFFORT_PROVIDERS:
        reasoning_effort = config.get("openai_reasoning_effort")
        kwargs = {**kwargs, "reasoning_effort": reasoning_effort} if reasoning_effort else kwargs

    elif provider == "anthropic":
        effort = config.get("anthropic_effort")
        kwargs = {**kwargs, "effort": effort} if effort else kwargs

    temperature = config.get("temperature")
    kwargs = {**kwargs, "temperature": float(temperature) if temperature is not None and temperature != "" else kwargs}

    max_retries = config.get("llm_max_retries")
    kwargs = {**kwargs, "max_retries": _coerce_max_retries(max_retries) if max_retries is not None and max_retries != "" else kwargs}

    max_tokens = config.get("max_tokens")
    key = "max_output_tokens" if provider == "google" else "max_tokens"
    kwargs = {**kwargs, key: _coerce_max_tokens(max_tokens) if max_tokens is not None and max_tokens != "" else kwargs}

    return kwargs
