    from collections import OrderedDict
    from typing import Any, Callable, Dict

    class MyClass:
        def __init__(self, enabled: bool = False, max_requests: int = 1000, asynchronous: bool = False):
            self._validate_max_requests(max_requests)
            self.enabled = enabled
            self.max_requests = max_requests
            self.dropped_count = 0
            self.last_id = 0
            self._records: OrderedDict[int, Any] = OrderedDict()
            self._contexts: Dict[Any, Dict[str, Callable[..., Any]]] = {}
            self._body_bytes = 0
            self._asynchronous = asynchronous
            self._generation = 0

        def _validate_max_requests(self, max_requests: int) -> None:
            if max_requests < 1:
                raise ValueError("max_requests must be greater than zero.")
