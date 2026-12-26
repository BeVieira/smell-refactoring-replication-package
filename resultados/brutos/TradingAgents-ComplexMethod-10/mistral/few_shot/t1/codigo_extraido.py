def _header(ticker: str, final_state: dict, settings: dict | None) -> str:
    lines = ["# Trading Analysis Report: {ticker}", ""]
    if final_state.get("trade_date"):
        lines.append(f"- Analysis date: {final_state['trade_date']}")
    if final_state.get("final_trade_decision"):
        lines.append(f"- Rating: {run_rating(final_state)}")
    lines.append(f"- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    models, analysts, vendors = _get_report_details(settings)
    lines.extend([f"- TradingAgents {settings.get('version', '?')}: {models}",
                  f"- Analysts: {', '.join(analysts)}; "
                  f"research debate rounds {settings.get('max_debate_rounds', '?')}, "
                  f"risk debate rounds {settings.get('max_risk_discuss_rounds', '?')}",
                  "- Data vendors: " + ", ".join(f"{k} {v}" for k, v in vendors.items())])

    if final_state.get("memory_note"):
        lines.append(f"- Memory log: {final_state['memory_note']}")

    return "\n".join(lines) + "\n\n"

def _get_report_details(settings):
    deep_provider = settings.get("deep_think_provider") or settings.get("llm_provider", "?")
    quick_provider = settings.get("quick_think_provider") or settings.get("llm_provider", "?")
    models = _get_models(deep_provider, quick_provider)
    analysts = analyst_names(settings.get("analysts"))
    vendors = {**(settings.get("data_vendors") or {}), **(settings.get("tool_vendors") or {})}
    return models, analysts, vendors

def _get_models(deep_provider, quick_provider):
    if deep_provider == quick_provider:
        return f"{deep_provider}, deep {settings.get('deep_think_llm', '?')}, quick {settings.get('quick_think_llm', '?')}"
    else:
        return (f"deep {deep_provider} {settings.get('deep_think_llm', '?')}, "
                f"quick {quick_provider} {settings.get('quick_think_llm', '?')}")
