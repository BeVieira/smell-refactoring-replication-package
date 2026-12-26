def _build_run_config(selections: dict, checkpoint: bool | None) -> dict:
    """Assemble the run config from interactive selections, honoring env precedence.

    Round counts and checkpoint follow "explicit env/flag wins": an env-applied
    value on DEFAULT_CONFIG is preserved unless the user overrode it on the CLI.
    """
    config = DEFAULT_CONFIG.copy()

    def set_rounds(rounds):
        for env_var, key in rounds:
            if not os.environ.get(env_var):
                config[key] = selections["research_depth"]
            else:
                console.print(
                    f"[green]✓ {key} from environment:[/green] {config[key]} "
                    f"(set by {env_var}, so the research depth you chose does not apply to it)"
                )

    set_rounds([
        ("TRADINGAGENTS_MAX_DEBATE_ROUNDS", "max_debate_rounds"),
        ("TRADINGAGENTS_MAX_RISK_ROUNDS", "max_risk_discuss_rounds")
    ])

    config["quick_think_llm"] = selections["quick_think_llm"]
    config["deep_think_llm"] = selections["deep_think_llm"]
    config["backend_url"] = selections["backend_url"]
    config["llm_provider"] = selections["llm_provider"].lower()

    for key in ("google_thinking_level", "openai_reasoning_effort", "anthropic_effort"):
        if selections.get(key) is not None:
            config[key] = selections[key]

    config["output_language"] = selections.get("output_language", "English")

    if checkpoint is not None:
        config["checkpoint_enabled"] = checkpoint

    return config
