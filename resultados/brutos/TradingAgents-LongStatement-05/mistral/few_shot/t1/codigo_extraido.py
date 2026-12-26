def get_instrument_context_from_state(state: Mapping[str, Any]) -> str:
    context = state.get("instrument_context")
    if context:
        return context

    company_of_interest = state["company_of_interest"]
    asset_type = state.get("asset_type", "stock")
    return build_instrument_context(company_of_interest, asset_type)

def build_instrument_context(company_of_interest: str, asset_type: str) -> str:
    return f'{company_of_interest}_{asset_type}'
