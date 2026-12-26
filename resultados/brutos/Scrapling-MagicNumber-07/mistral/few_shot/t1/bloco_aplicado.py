    MIN_VALID_MAX_REQUESTS = 1

    class RequestHandler:
        def __init__(self, enabled: bool = False, max_requests: int = MIN_VALID_MAX_REQUESTS, asynchronous: bool = False):
            if max_requests < MIN_VALID_MAX_REQUESTS:
                raise ValueError("max_requests must be greater than zero.")
            self.enabled = enabled
            self.max_requests = max_requests
            self.dropped_count = 0
            self.last_id = 0
            self._records: OrderedDict[int, Response] = OrderedDict()
            self._contexts: Dict[Any, Dict[str, Callable[..., Any]]] = {}
            self._body_bytes = 0
            self._asynchronous = asynchronous
            self._generation = 0
