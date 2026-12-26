NUM_TOP_MODELS = 5
MAX_MODELS = len(_fetch_openrouter_models())
MAINSTREAM_PROVIDERS = ["google", "microsoft", "facebook"]

def select_openrouter_model(mode: str, default=None) -> str:
    models = _fetch_openrouter_models()  # newest first
    mainstream = [
        (name, mid) for name, mid in models
        if not mid.startswith("~")  # skip variant/alias duplicate routes
        and mid.split("/", 1)[0] in MAINSTREAM_PROVIDERS
    ]
    top = mainstream if mainstream else models[:NUM_TOP_MODELS]
    return _select_listed_model(
        f"Select Your [{mode.title()}-Thinking] OpenRouter Model (latest available):", top, default,
        lambda: _require_text("Enter OpenRouter model ID (e.g. google/gemma-4-26b-a4b-it):",
                              "Please enter a model ID."))
