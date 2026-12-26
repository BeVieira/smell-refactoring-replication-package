def get_instrument_context_from_state(state: Mapping[str, Any]) -> str:
    """Return the instrument context for the current run."""
    context = state.get("instrument_context")
    if context and context.strip():
        return context

    company_of_interest = state["company_of_interest"]
    asset_type = state.get("asset_type", "stock")

    return build_instrument_context(company_of_interest, asset_type)
