from datetime import datetime

def _header(ticker: str, final_state: dict, settings: dict | None) -> str:
    """Generates the report header."""
    lines = [
        f"# Trading Analysis Report: {ticker}",
        f"- Analysis date: {final_state.get('trade_date') or '?'}",
        f"- Rating: {run_rating(final_state) or '?'}",
        f"- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
    ]

    if settings:
        lines.extend(
            [
                f"- TradingAgents {settings.get('version', '?')}: {models(settings)}",
                f"- Analysts: {analysts(settings)}, "
                f"research debate rounds {settings.get('max_debate_rounds', '?')}, "
                f"risk debate rounds {settings.get('max_risk_discuss_rounds', '?')}",
                f"- Data vendors: {vendors(settings)}",
            ]
        )

    if final_state.get("memory_note"):
        lines.append(f"- Memory log: {final_state['memory_note']}")

    return "\n".join(lines) + "\n\n"

def models(settings: dict) -> str:
    """Returns the models used for analysis."""
    deep_provider = settings.get("deep_think_provider") or settings.get("llm_provider", "?")
    quick_provider = settings.get("quick_think_provider") or settings.get("llm_provider", "?")

    if deep_provider == quick_provider:
        return f"{deep_provider}, deep {settings.get('deep_think_llm', '?')}, quick {settings.get('quick_think_llm', '?')}"
    else:
        return (
            f"deep {deep_provider} {settings.get('deep_think_llm', '?')}, "
            f"quick {quick_provider} {settings.get('quick_think_llm', '?')}"
        )

def analysts(settings: dict) -> str:
    """Returns the analyst names."""
    return ", ".join(analyst_names(settings.get("analysts")))

def vendors(settings: dict) -> str:
    """Returns the data and tool vendors."""
    vendors = {**(settings.get("data_vendors") or {}), **(settings.get("tool_vendors") or {})}
    return ", ".join(f"{k} {v}" for k, v in vendors.items())
