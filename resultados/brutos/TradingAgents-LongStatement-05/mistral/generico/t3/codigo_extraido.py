class State:
    def __init__(self, company_of_interest, asset_type: Optional[str] = None):
        self.company_of_interest = company_of_interest
        self.asset_type = asset_type
        self._instrument_context = None

    @property
    def instrument_context(self) -> str:
        return self._instrument_context if self._instrument_context else build_instrument_context(self.company_of_interest, self.asset_type)

    @cached_property
    def _instrument_context(self) -> Optional[str]:
        return self._instrument_context

    def get_instrument_context(self) -> str:
        return self.instrument_context

    def _build_instrument_context(self, company_of_interest, asset_type: Optional[str] = None) -> str:
        return build_instrument_context(company_of_interest, asset_type)

def build_instrument_context(company_of_interest, asset_type: Optional[str] = None) -> str:
    # Implementation of the build_instrument_context function
    pass
