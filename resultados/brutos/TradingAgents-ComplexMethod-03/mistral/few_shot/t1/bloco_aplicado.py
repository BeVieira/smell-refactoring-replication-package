def _build_run_config(selections: dict, checkpoint: bool | None) -> dict:
    config = DEFAULT_CONFIG.copy()

    rounds = (
        ("TRADINGAGENTS_MAX_DEBATE_ROUNDS", "max_debate_rounds"),
        ("TRADINGAGENTS_MAX_RISK_ROUNDS", "max_risk_discuss_rounds"),
    )

    def _set_rounds(env_var, key):
        if not os.environ.get(env_var):
            config[key] = selections["research_depth"]
        elif depth_from_env():
            console.print(
                f"[green]✓ {key} from environment:[/green] {config[key]} "
                f"(set by {env_var}, so the research depth you chose does not apply to it)"
            )

    for env_var, key in rounds:
        _set_rounds(env_var, key)

    _set_config_value("quick_think_llm", selections["quick_think_llm"])
    _set_config_value("deep_think_llm", selections["deep_think_llm"])
    _set_config_value("backend_url", selections["backend_url"])
    _set_config_value("llm_provider", selections["llm_provider"].lower())

    def _set_provider_config(key):
        if selections.get(key) is not None:
            config[key] = selections[key]

    (_set_provider_config("google_thinking_level"),
     _set_provider_config("openai_reasoning_effort"),
     _set_provider_config("anthropic_effort"))

    _set_config_value("output_language", selections.get("output_language", "English"))

    def _set_checkpoint():
        if checkpoint is not None:
            config["checkpoint_enabled"] = checkpoint

    _set_checkpoint()

    return config

def _set_config_value(key, value):
    console.print(f"[green]✓ {key}:[/green] {value}")
    config[key] = value
