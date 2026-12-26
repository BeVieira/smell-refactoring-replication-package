    from typing import Dict, OrderedDict, Any, Callable, TypeVar, Union
    import sys
    from collections.abc import OrderedDict as OrderedDictABC

    T = TypeVar('T')

    class Response:
        pass

    class Context:
        def __init__(self, context: Dict[str, Callable[..., Any]]):
            self.context = context

    class RequestHandler:
        def __init__(
            self,
            enabled: bool = False,
            max_requests: int = 1000,
            asynchronous: bool = False,
            check_max_requests: bool = True,
        ):
            self.enabled = enabled
            self._max_requests = max_requests
            self.dropped_count = 0
            self.last_id = 0
            self._records: OrderedDict[int, Response] = OrderedDict()
            self._contexts: Dict[Any, Context] = {}
            self._body_bytes = 0
            self._asynchronous = asynchronous
            self._generation = 0

            if check_max_requests and max_requests < 1:
                raise ValueError("max_requests must be greater than zero.")
