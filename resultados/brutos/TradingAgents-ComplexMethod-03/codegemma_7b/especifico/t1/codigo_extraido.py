def _build_run_config(selections: dict, checkpoint: bool | None) -> dict:
    """Assemble the run config from interactive selections, honoring env precedence."""
    config = _set_rounds_from_env_or_selection(selections)
    config.update({
        "quick_think_llm": selections["quick_think_llm"],
        "deep_think_llm": selections["deep_think_llm"],
        "backend_url": selections["backend_url"],
        "llm_provider": selections["llm_provider"].lower(),
        "google_thinking_level": selections.get("google_thinking_level"),
        "openai_reasoning_effort": selections.get("openai_reasoning_effort"),
        "anthropic_effort": selections.get("anthropic_effort"),
        "output_language": selections.get("output_language", "English"),
        "checkpoint_enabled": checkpoint or os.environ.get("TRADINGAGENTS_CHECKPOINT_ENABLED"),
    })
    return config

def _set_rounds_from_env_or_selection(selections: dict) -> dict:
    """Set max debate and risk discussion rounds based on user selection or environment variable."""
    rounds = (("TRADINGAGENTS_MAX_DEBATE_ROUNDS", "max_debate_rounds"),
              ("TRADINGAGENTS_MAX_RISK_ROUNDS", "max_risk_discuss_rounds"))
    config = {}
    depth_was_asked = not depth_from_env()
    for env_var, key in rounds:
        if not os.environ.get(env_var):
            config[key] = selections["research_depth"]
        elif depth_was_asked:
            console.print(
                f"[green]✓ {key} from environment:[/green] {config[key]} "
                f"(set by {env_var}, so the research depth you chose does not apply to it)"
            )
    return config
