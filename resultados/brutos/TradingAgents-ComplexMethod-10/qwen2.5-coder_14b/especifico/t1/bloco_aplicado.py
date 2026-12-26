def _header(ticker: str, final_state: dict, settings: dict | None) -> str:
    """The report's title and what produced it: analysis date, version, models, analysts, vendors."""
    lines = [f"# Trading Analysis Report: {ticker}", ""]
    _add_analysis_date(final_state, lines)
    _add_rating(final_state, lines)
    _add_generation_time(lines)
    if settings:
        _add_models_and_providers(settings, lines)
        _add_analysts_and_debates(settings, lines)
        _add_vendors(settings, lines)
    _add_memory_note(final_state, lines)
    return "\n".join(lines) + "\n\n"

def _add_analysis_date(final_state, lines):
    if final_state.get("trade_date"):
        lines.append(f"- Analysis date: {final_state['trade_date']}")

def _add_rating(final_state, lines):
    if final_state.get("final_trade_decision"):
        lines.append(f"- Rating: {run_rating(final_state)}")

def _add_generation_time(lines):
    lines.append(f"- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def _add_models_and_providers(settings, lines):
    s = settings.get
    deep_provider = s("deep_think_provider") or s("llm_provider", "?")
    quick_provider = s("quick_think_provider") or s("llm_provider", "?")
    if deep_provider == quick_provider:
        models = f"{deep_provider}, deep {s('deep_think_llm', '?')}, quick {s('quick_think_llm', '?')}"
    else:
        models = (f"deep {deep_provider} {s('deep_think_llm', '?')}, "
                  f"quick {quick_provider} {s('quick_think_llm', '?')}")
    lines.append(f"- TradingAgents {s('version', '?')}: {models}")

def _add_analysts_and_debates(settings, lines):
    s = settings.get
    lines.append(f"- Analysts: {', '.join(analyst_names(s('analysts')))}; "
                 f"research debate rounds {s('max_debate_rounds', '?')}, "
                 f"risk debate rounds {s('max_risk_discuss_rounds', '?')}")

def _add_vendors(settings, lines):
    vendors = {**(s("data_vendors") or {}), **(s("tool_vendors") or {})}
    if vendors:
        lines.append("- Data vendors: " + ", ".join(f"{k} {v}" for k, v in vendors.items()))

def _add_memory_note(final_state, lines):
    if final_state.get("memory_note"):
        lines.append(f"- Memory log: {final_state['memory_note']}")
