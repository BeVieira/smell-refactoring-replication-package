def _get_rounds(selections, env_rounds):
    rounds = {
        "max_debate_rounds": "TRADINGAGENTS_MAX_DEBATE_ROUNDS",
        "max_risk_discuss_rounds": "TRADINGAGENTS_MAX_RISK_ROUNDS"
    }
    depth_was_asked = not depth_from_env()
    config = {}
    for env_var, key in rounds.items():
        if not os.environ.get(env_var):
            config[key] = selections["research_depth"]
        elif depth_was_asked:
            config[key] = selections[key]
    return config

def _build_run_config(selections: dict, checkpoint: bool | None) -> dict:
    config = DEFAULT_CONFIG.copy()
    config.update(_get_rounds(selections, rounds=None))
    config["quick_think_llm"] = selections["quick_think_llm"]
    config["deep_think_llm"] = selections["deep_think_llm"]
    config["backend_url"] = selections["backend_url"]
    config["llm_provider"] = selections["llm_provider"].lower()
    config.update(_get_rounds(selections, rounds=("google_thinking_level", "openai_reasoning_effort", "anthropic_effort")))
    config["output_language"] = selections.get("output_language", "English")
    if checkpoint is not None:
        config["checkpoint_enabled"] = checkpoint
    return config
