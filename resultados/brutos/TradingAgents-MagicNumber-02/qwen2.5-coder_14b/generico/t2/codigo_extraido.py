def select_openrouter_model(mode: str, default=None) -> str:
    """Select an OpenRouter model from the newest available, or enter a custom ID.

    ``mode`` ("quick"/"deep") labels the prompt so the two consecutive
    OpenRouter selections are distinguishable, like the other providers (#1000).
    """
    models = _fetch_openrouter_models()  # newest first

    def is_mainstream_model(name, mid):
        return not mid.startswith("~") and mid.split("/", 1)[0] in _OPENROUTER_MAINSTREAM

    mainstream_models = [(name, mid) for name, mid in models if is_mainstream_model(name, mid)]
    top_models = (mainstream_models or models)[:_TOP_MODELS_LIMIT]

    return _select_listed_model(
        f"Select Your [{mode.title()}-Thinking] OpenRouter Model (latest available):",
        top_models, default,
        lambda: _require_text("Enter OpenRouter model ID (e.g. google/gemma-4-26b-a4b-it):",
                              "Please enter a model ID."))

_TOP_MODELS_LIMIT = 5
