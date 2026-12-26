def get_instrument_context_from_state(state: Mapping[str, Any]) -> str:
    """Return the instrument context from the state."""
    context = state.get("instrument_context")
    if context:
        return context.strip()
    return build_instrument_context(
        str(state["company_of_interest"]),
        state.get("asset_type", "stock"),
    )
