from collections.abc import MutableMapping
import os
from typing import Dict, Any
import console

class ConfigurableDict(MutableMapping):
    def __init__(self, config: Dict[str, Any]):
        self._config = config.copy()

    def __getitem__(self, key: str) -> Any:
        return self._config[key]

    def __setitem__(self, key: str, value: Any):
        self._config[key] = value

    def __delitem__(self, key: str):
        del self._config[key]

    def __len__(self) -> int:
        return len(self._config)

    def items(self) -> Dict[str, Any]:
        return self._config.items()

DEFAULT_CONFIG = ConfigurableDict({
    "max_debate_rounds": None,
    "max_risk_discuss_rounds": None,
    "quick_think_llm": None,
    "deep_think_llm": None,
    "backend_url": None,
    "llm_provider": None,
    "google_thinking_level": None,
    "openai_reasoning_effort": None,
    "anthropic_effort": None,
    "output_language": "English",
    "checkpoint_enabled": False,
})

def _env_var_precedence(selections: Dict[str, Any], key: str) -> Any:
    env_var = f"TRADINGAGENTS_{key.upper()}_ENABLED"
    if os.environ.get(env_var):
        return os.environ.get(env_var)
    return selections.get(key)

def _build_run_config(selections: Dict[str, Any], checkpoint: bool | None) -> Dict[str, Any]:
    config = DEFAULT_CONFIG.copy()

    rounds = [
        ("max_debate_rounds", "TRADINGAGENTS_MAX_DEBATE_ROUNDS"),
        ("max_risk_discuss_rounds", "TRADINGAGENTS_MAX_RISK_ROUNDS"),
    ]

    depth_was_asked = not depth_from_env()

    for key, env_var in rounds:
        config[key] = _env_var_precedence(selections, key) if not depth_was_asked else selections["research_depth"]

    config["quick_think_llm"] = selections["quick_think_llm"]
    config["deep_think_llm"] = selections["deep_think_llm"]
    config["backend_url"] = selections["backend_url"]
    config["llm_provider"] = selections["llm_provider"].lower()

    for key in ("google_thinking_level", "openai_reasoning_effort", "anthropic_effort"):
        config[key] = selections.get(key) if selections.get(key) is not None else config[key]

    config["output_language"] = selections.get("output_language", "English")

    if checkpoint is not None:
        config["checkpoint_enabled"] = checkpoint

    return config
