from datetime import datetime

def _header(ticker: str, final_state: dict, settings: dict | None) -> str:
    """The report's title and what produced it: analysis date, version, models, analysts, vendors."""
    lines = [f"# Trading Analysis Report: {ticker}", ""]
    
    def append_if_present(key: str, label: str):
        if final_state.get(key):
            lines.append(f"- {label}: {final_state[key]}")
    
    def get_setting(key: str, default: str = "?") -> str:
        return settings.get(key, default) if settings else default
    
    def format_models():
        deep_provider = get_setting("deep_think_provider") or get_setting("llm_provider", "?")
        quick_provider = get_setting("quick_think_provider") or get_setting("llm_provider", "?")
        if deep_provider == quick_provider:
            return f"{deep_provider}, deep {get_setting('deep_think_llm', '?')}, quick {get_setting('quick_think_llm', '?')}"
        else:
            return (f"deep {deep_provider} {get_setting('deep_think_llm', '?')}, "
                    f"quick {quick_provider} {get_setting('quick_think_llm', '?')}")
    
    def format_vendors():
        vendors = {**(get_setting("data_vendors") or {}), **(get_setting("tool_vendors") or {})}
        return ", ".join(f"{k} {v}" for k, v in vendors.items()) if vendors else ""
    
    append_if_present("trade_date", "Analysis date")
    append_if_present("final_trade_decision", "Rating")
    lines.append(f"- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if settings:
        lines.append(f"- TradingAgents {get_setting('version', '?')}: {format_models()}")
        lines.append(f"- Analysts: {', '.join(get_setting('analysts', []))}; "
                     f"research debate rounds {get_setting('max_debate_rounds', '?')}, "
                     f"risk debate rounds {get_setting('max_risk_discuss_rounds', '?')}")
        vendors_str = format_vendors()
        if vendors_str:
            lines.append(f"- Data vendors: {vendors_str}")
    
    append_if_present("memory_note", "Memory log")
    
    return "\n".join(lines) + "\n\n"
