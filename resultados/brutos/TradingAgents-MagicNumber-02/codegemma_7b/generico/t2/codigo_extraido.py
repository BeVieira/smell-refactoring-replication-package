def select_openrouter_model(mode: str, default=None) -> str:
    """Select an OpenRouter model from the newest available, or enter a custom ID.

    ``mode`` ("quick"/"deep") labels the prompt so the two consecutive
    OpenRouter selections are distinguishable, like the other providers (#1000).
    """

    def get_model_list():
        models = _fetch_openrouter_models()  # newest first
        return [(name, mid) for name, mid in models if not mid.startswith("~")]

    def get_top_models(model_list):
        return model_list[:5]

    def get_model_selection_prompt(mode, top_models):
        return f"Select Your [{mode.title()}-Thinking] OpenRouter Model (latest available):"

    def get_custom_model_prompt():
        return "Enter OpenRouter model ID (e.g. google/gemma-4-26b-a4b-it):"

    def get_error_message():
        return "Please enter a model ID."

    model_list = get_model_list()
    top_models = get_top_models(model_list)
    prompt = get_model_selection_prompt(mode, top_models)
    custom_prompt = get_custom_model_prompt()
    error_message = get_error_message()

    return _select_listed_model(prompt, top_models, default, lambda: _require_text(custom_prompt, error_message))

