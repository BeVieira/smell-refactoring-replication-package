import os

def _build_run_config(selections: dict, checkpoint: bool | None) -> dict:
    """Assemble the run config from interactive selections, honoring env precedence.

    Round counts and checkpoint follow "explicit env/flag wins": an env-applied
    value on DEFAULT_CONFIG is preserved unless the user overrode it on the CLI.
    """
    config = DEFAULT_CONFIG.copy()
    _handle_rounds_config(config, selections)
    _handle_llm_config(config, selections)
    _handle_provider_specific_config(config, selections)
    _handle_output_language(config, selections)
    _handle_checkpoint_config(config, checkpoint)
    return config

def _handle_rounds_config(config: dict, selections: dict):
    rounds = (("TRADINGAGENTS_MAX_DEBATE_ROUNDS", "max_debate_rounds"),
              ("TRADINGAGENTS_MAX_RISK_ROUNDS", "max_risk_discuss_rounds"))
    depth_was_asked = not depth_from_env()
    for env_var, key in rounds:
        if not os.environ.get(env_var):
            config[key] = selections["research_depth"]
        elif depth_was_asked:
            console.print(
                f"[green]✓ {key} from environment:[/green] {config[key]} "
                f"(set by {env_var}, so the research depth you chose does not apply to it)"
            )

def _handle_llm_config(config: dict, selections: dict):
    config["quick_think_llm"] = selections["quick_think_llm"]
    config["deep_think_llm"] = selections["deep_think_llm"]
    config["backend_url"] = selections["backend_url"]
    config["llm_provider"] = selections["llm_provider"].lower()

def _handle_provider_specific_config(config: dict, selections: dict):
    for key in ("google_thinking_level", "openai_reasoning_effort", "anthropic_effort"):
        if selections.get(key) is not None:
            config[key] = selections[key]

def _handle_output_language(config: dict, selections: dict):
    config["output_language"] = selections.get("output_language", "English")

def _handle_checkpoint_config(config: dict, checkpoint: bool | None):
    if checkpoint is not None:
        config["checkpoint_enabled"] = checkpoint
