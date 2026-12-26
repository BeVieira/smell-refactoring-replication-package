def _header_helper(ticker, final_state, settings):
    lines = [f"# Trading Analysis Report: {ticker}", ""]
    if final_state.get("trade_date"):
        lines.append(f"- Analysis date: {final_state['trade_date']}")
    lines.append(f"- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    if settings:
        lines = _models(settings, lines)
        lines.append(f"- Analysts: {', '.join(analyst_names(settings['analysts']))}; "
                     f"research debate rounds {settings['max_debate_rounds']}, "
                     f"risk debate rounds {settings['max_risk_discuss_rounds']}")
        lines.append("- Data vendors: " + ", ".join(f"{k} {v}" for k, v in _vendors(settings).items()))

    if final_state.get("memory_note"):
        lines.append(f"- Memory log: {final_state['memory_note']}")
    return "\n".join(lines) + "\n\n"

def _models(settings, lines):
    deep_provider = settings.get("deep_think_provider") or settings.get("llm_provider", "?")
    quick_provider = settings.get("quick_think_provider") or settings.get("llm_provider", "?")
    if deep_provider == quick_provider:
        models = f"{deep_provider}, deep {settings.get('deep_think_llm', '?')}, quick {settings.get('quick_think_llm', '?')}"
    else:
        models = (f"deep {deep_provider} {settings.get('deep_think_llm', '?')}, "
                  f"quick {quick_provider} {settings.get('quick_think_llm', '?')}")
    lines.append(f"- TradingAgents {settings.get('version', '?')}: {models}")
    return lines

def _vendors(settings):
    return {**(settings.get("data_vendors") or {}), **(settings.get("tool_vendors") or {})}
