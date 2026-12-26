def _get_context_from_state(state: Mapping[str, Any]) -> str:
    context = state.get("instrument_context")
    return context if isinstance(context, str) and context.strip() else build_instrument_context(
        state["company_of_interest"], state.get("asset_type", "stock")
    )

def get_instrument_context_from_state(state: Mapping[str, Any]) -> str:
    context = _get_context_from_state(state)
    return context
