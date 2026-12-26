def _header(ticker: str, final_state: dict, settings: dict | None) -> str:
    """The report's title and what produced it: analysis date, version, models, analysts, vendors."""
    lines = [f"# Trading Analysis Report: {ticker}", ""]
    _append_analysis_date(lines, final_state)
    _append_rating(lines, final_state)
    _append_generated_date(lines)
    _append_models(lines, settings)
    _append_analysts(lines, settings)
    _append_vendors(lines, settings)
    _append_memory_note(lines, final_state)
    return "\n".join(lines) + "\n\n"

def _append_analysis_date(lines: list[str], final_state: dict):
    if final_state.get("trade_date"):
        lines.append(f"- Analysis date: {final_state['trade_date']}")

def _append_rating(lines: list[str], final_state: dict):
    if final_state.get("final_trade_decision"):
        lines.append(f"- Rating: {run_rating(final_state)}")

def _append_generated_date(lines: list[str]):
    lines.append(f"- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

def _append_models(lines: list[str], settings: dict | None):
    if settings:
        s = settings.get
        deep_provider = s("deep_think_provider") or s("llm_provider", "?")
        quick_provider = s("quick_think_provider") or s("llm_provider", "?")
        if deep_provider == quick_provider:
            models = f"{deep_provider}, deep {s('deep_think_llm', '?')}, quick {s('quick_think_llm', '?')}"
        else:   # each tier on its own provider (#1440)
            models = (f"deep {deep_provider} {s('deep_think_llm', '?')}, "
                      f"quick {quick_provider} {s('quick_think_llm', '?')}")
        lines.append(f"- TradingAgents {s('version', '?')}: {models}")

def _append_analysts(lines: list[str], settings: dict | None):
    if settings:
        lines.append(f"- Analysts: {', '.join(analyst_names(s('analysts')))}; "
                     f"research debate rounds {s('max_debate_rounds', '?')}, "
                     f"risk debate rounds {s('max_risk_discuss_rounds', '?')}")

def _append_vendors(lines: list[str], settings: dict | None):
    if settings:
        vendors = {**(s("data_vendors") or {}), **(s("tool_vendors") or {})}
        if vendors:
            lines.append("- Data vendors: " + ", ".join(f"{k} {v}" for k, v in vendors.items()))

def _append_memory_note(lines: list[str], final_state: dict):
    if final_state.get("memory_note"):
        lines.append(f"- Memory log: {final_state['memory_note']}")
