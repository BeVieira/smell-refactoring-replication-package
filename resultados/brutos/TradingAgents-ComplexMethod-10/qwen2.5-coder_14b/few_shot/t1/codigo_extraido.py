def _header(ticker: str, final_state: dict, settings: dict | None) -> str:
    """The report's title and what produced it: analysis date, version, models, analysts, vendors."""
    lines = [f"# Trading Analysis Report: {ticker}", ""]
    _add_analysis_date(lines, final_state)
    _add_rating(lines, final_state)
    _add_generated_time(lines)
    if settings:
        _add_settings(lines, settings)
    _add_memory_note(lines, final_state)
    return "\n".join(lines) + "\n\n"

def _add_analysis_date(lines, final_state):
    if final_state.get("trade_date"):
        lines.append(f"- Analysis date: {final_state['trade_date']}")

def _add_rating(lines, final_state):
    if final_state.get("final_trade_decision"):
        lines.append(f"- Rating: {run_rating(final_state)}")

def _add_generated_time(lines):
    lines.append(f"- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def _add_settings(lines, settings):
    s = settings.get
    deep_provider = s("deep_think_provider") or s("llm_provider", "?")
    quick_provider = s("quick_think_provider") or s("llm_provider", "?")
    models = _format_models(deep_provider, quick_provider, s)
    lines.append(f"- TradingAgents {s('version', '?')}: {models}")
    lines.append(_format_analysts(s))
    _add_vendors(lines, settings)

def _format_models(deep_provider, quick_provider, s):
    if deep_provider == quick_provider:
        return f"{deep_provider}, deep {s('deep_think_llm', '?')}, quick {s('quick_think_llm', '?')}"
    else:
        return (f"deep {deep_provider} {s('deep_think_llm', '?')}, "
                f"quick {quick_provider} {s('quick_think_llm', '?')}")

def _format_analysts(s):
    return (f"- Analysts: {', '.join(analyst_names(s('analysts')))}; "
            f"research debate rounds {s('max_debate_rounds', '?')}, "
            f"risk debate rounds {s('max_risk_discuss_rounds', '?')}")

def _add_vendors(lines, settings):
    s = settings.get
    vendors = {**(s("data_vendors") or {}), **(s("tool_vendors") or {})}
    if vendors:
        lines.append("- Data vendors: " + ", ".join(f"{k} {v}" for k, v in vendors.items()))

def _add_memory_note(lines, final_state):
    if final_state.get("memory_note"):
        lines.append(f"- Memory log: {final_state['memory_note']}")
