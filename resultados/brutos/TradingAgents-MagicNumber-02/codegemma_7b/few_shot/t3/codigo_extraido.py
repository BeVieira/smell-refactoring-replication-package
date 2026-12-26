_OPENROUTER_MAINSTREAM = {"google", "gpt4all", "anthropic", "palm", "together"}

def select_openrouter_model(mode: str, default=None) -> str:
    """Select an OpenRouter model from the newest available, or enter a custom ID.

    ``mode`` ("quick"/"deep") labels the prompt so the two consecutive
    OpenRouter selections are distinguishable, like the other providers (#1000).
    """
    models = _fetch_openrouter_models()  # newest first
    top = models[:5]  # Limit to top 5 models
    return _select_listed_model(
        f"Select Your [{mode.title()}-Thinking] OpenRouter Model (latest available):", top, default,
        lambda: _require_text("Enter OpenRouter model ID (e.g. google/gemma-4-26b-a4b-it):",
                              "Please enter a model ID."))

def _fetch_openrouter_models() -> list[tuple[str, str]]:
    """Fetch the list of available OpenRouter models."""
    # Replace with actual logic to fetch models from OpenRouter API or other source.
    return [("google", "google/gemma-4-26b-a4b-it"), ("gpt4all", "gpt4all-j"), ...]
