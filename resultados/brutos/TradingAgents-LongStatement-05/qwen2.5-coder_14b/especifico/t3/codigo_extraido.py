def get_instrument_context_from_state(state: Mapping[str, Any]) -> str:
    """Return the instrument context for the current run.

    Prefers the identity-resolved context computed once at run start and
    stored on the state (see ``TradingAgentsGraph.resolve_instrument_context``).
    Falls back to a ticker-only context — with no network lookup — when the
    state was constructed without it (bare programmatic states, tests), so a
    consumer is never forced to make a yfinance call mid-graph.
    """
    context = state.get("instrument_context")
    if isinstance(context, str) and context.strip():
        return context
    company_of_interest = str(state["company_of_interest"])
    asset_type = state.get("asset_type", "stock")
    return build_instrument_context(company_of_interest, asset_type)

def build_instrument_context(company_of_interest: str, asset_type: str) -> str:
    # Placeholder for the actual implementation of build_instrument_context
    # This should be replaced with the actual logic to build the instrument context
    return f"{company_of_interest}:{asset_type}"
