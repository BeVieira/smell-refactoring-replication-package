from typing import List, Optional
import re

OPENROUTER_MAINSTREAM = frozenset(["google", "microsoft", "samsung"])

def _fetch_openrouter_models() -> List[(str, str)]:
    # ... (assuming this function returns a list of tuples where the first element is the model name and the second is the model ID)
    pass

def _select_listed_model(prompt: str, options: List[str], default: Optional[str], validator: callable) -> str:
    selected = default
    while selected not in options:
        selected = validator(prompt)
    return selected

def _require_text(prompt: str, error_message: str) -> str:
    while True:
        user_input = input()
        if re.match(r'^[a-zA-Z0-9/]+$', user_input):
            return user_input
        print(error_message)

def _get_mainstream_and_latest_models(models: List[(str, str)]) -> List[str]:
    mainstream = [name for name, mid in models if not re.match(r'^~\w+', mid) and mid.split("/", 1)[0] in OPENROUTER_MAINSTREAM]
    return mainstream + sorted(models, key=lambda x: x[1])[:len(mainstream)]

def select_openrouter_model(mode: str, default=None) -> str:
    models = _fetch_openrouter_models()
    top = _get_mainstream_and_latest_models(models)
    return _select_listed_model(
        f"Select Your [{mode.title()}-Thinking] OpenRouter Model (latest available):", top, default,
        lambda: _require_text(f"Enter OpenRouter model ID (e.g. google/gemma-4-26b-a4b-it):",
                              "Please enter a model ID."))
