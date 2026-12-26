from typing import Mapping, Optional
from functools import cached_property

class State:
    def __init__(self, company_of_interest, asset_type: Optional[str] = None, instrument_context: Optional[str] = None):
        self.company_of_interest = company_of_interest
        self.asset_type = asset_type
        self.instrument_context = instrument_context

    @cached_property
    def instrument_context(self) -> str:
        return self._instrument_context if self._instrument_context else build_instrument_context(self.company_of_interest, self.asset_type)

    @property
    def _instrument_context(self) -> Optional[str]:
        return self.instrument_context

def get_instrument_context_from_state(state: State) -> str:
    return state.instrument_context
