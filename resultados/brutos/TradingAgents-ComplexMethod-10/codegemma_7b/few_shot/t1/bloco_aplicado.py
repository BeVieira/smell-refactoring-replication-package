def _header(ticker: str, final_state: dict, settings: dict | None) -> str:
    """The report's title and what produced it: analysis date, version, models, analysts, vendors."""
    lines = [f"# Trading Analysis Report: {ticker}", ""]
    lines.append(f"- Analysis date: {final_state.get('trade_date')}")
    lines.append(f"- Rating: {run_rating(final_state)}")
    lines.append(f"- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"- TradingAgents {settings.get('version', '?')}: {models(settings)}")
    lines.append(f"- Analysts: {analyst_names(settings.get('analysts'))}")
    lines.append(f"- Memory log: {final_state.get('memory_note')}")
    return "\n".join(lines) + "\n\n"

def models(settings: dict) -> str:
    deep_provider = settings.get("deep_think_provider") or settings.get("llm_provider", "?")
    quick_provider = settings.get("quick_think_provider") or settings.get("llm_provider", "?")
    if deep_provider == quick_provider:
        return f"{deep_provider}, deep {settings.get('deep_think_llm', '?')}, quick {settings.get('quick_think_llm', '?')}"
    else:   # each tier on its own provider (#1440)
        return (f"deep {deep_provider} {settings.get('deep_think_llm', '?')}, "
                f"quick {quick_provider} {settings.get('quick_think_llm', '?')}")

def analyst_names(analysts: list) -> str:
    return ", ".join(analysts)
