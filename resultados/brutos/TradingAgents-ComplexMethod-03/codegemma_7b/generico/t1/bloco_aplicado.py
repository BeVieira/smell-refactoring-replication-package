def _build_run_config(selections: dict, checkpoint: bool | None) -> dict:
    """Assemble the run config from interactive selections, honoring env precedence."""
    config = DEFAULT_CONFIG.copy()
    rounds = (
        ("TRADINGAGENTS_MAX_DEBATE_ROUNDS", "max_debate_rounds"),
        ("TRADINGAGENTS_MAX_RISK_ROUNDS", "max_risk_discuss_rounds"),
    )

    def set_config_value(env_var, key):
        if not os.environ.get(env_var):
            config[key] = selections["research_depth"]
        else:
            console.print(
                f"[green]✓ {key} from environment:[/green] {config[key]} "
                f"(set by {env_var}, so the research depth you chose does not apply to it)"
            )

    depth_was_asked = not depth_from_env()
    for env_var, key in rounds:
        if depth_was_asked:
            set_config_value(env_var, key)

    config.update({
        "quick_think_llm": selections["quick_think_llm"],
        "deep_think_llm": selections["deep_think_llm"],
        "backend_url": selections["backend_url"],
        "llm_provider": selections["llm_provider"].lower(),
        "google_thinking_level": selections.get("google_thinking_level"),
        "openai_reasoning_effort": selections.get("openai_reasoning_effort"),
        "anthropic_effort": selections.get("anthropic_effort"),
        "output_language": selections.get("output_language", "English"),
    })

    if checkpoint is not None:
        config["checkpoint_enabled"] = checkpoint

    return config
