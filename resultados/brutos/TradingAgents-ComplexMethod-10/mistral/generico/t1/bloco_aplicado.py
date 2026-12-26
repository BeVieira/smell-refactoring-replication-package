from datetime import datetime
from typing import Dict, Optional

def _get_setting(settings: Optional[Dict], key: str, default: str) -> str:
    return settings.get(key, default)

def _analyst_names(analysts: Optional[Dict]) -> str:
    return ', '.join(analysts) if analysts else ''

def _header(ticker: str, final_state: Dict, settings: Optional[Dict]) -> str:
    lines = [f"# Trading Analysis Report: {ticker}", ""]
    if final_state.get("trade_date"):
        lines.append(f"- Analysis date: {final_state['trade_date']}")
    if final_state.get("final_trade_decision"):
        lines.append(f"- Rating: {run_rating(final_state)}")
    lines.append(f"- Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    deep_provider, quick_provider = (_get_setting(settings, key, "?") for key in ("deep_think_provider", "quick_think_provider"))
    models = (f"deep {deep_provider} {_get_setting('deep_think_llm', '?')}, "
              f"quick {quick_provider} {_get_setting('quick_think_llm', '?')}") if deep_provider != quick_provider else f"{deep_provider}, deep {_get_setting('deep_think_llm', '?')}, quick {_get_setting('quick_think_llm', '?')}"
    lines.append(f"- TradingAgents {_get_setting('version', '?')}: {models}")
    lines.append(f"- Analysts: {_analyst_names(final_state.get('analysts'))}; "
                 f"research debate rounds {_get_setting('max_debate_rounds', '?')}, "
                 f"risk debate rounds {_get_setting('max_risk_discuss_rounds', '?')}")

    vendors = {**(_get_setting("data_vendors", {})), **( _get_setting("tool_vendors", {}) )}
    if vendors:
        lines.append("- Data vendors: " + ', '.join(f"{k} {v}" for k, v in vendors.items()))

    if final_state.get("memory_note"):
        lines.append(f"- Memory log: {final_state['memory_note']}")
    return "\n".join(lines) + "\n\n"
