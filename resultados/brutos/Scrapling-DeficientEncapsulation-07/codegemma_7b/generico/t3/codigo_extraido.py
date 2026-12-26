from typing import cast

class SessionManager:
    """Manages pre-configured session instances."""

    def __init__(self) -> None:
        self._sessions: dict[str, Session] = {}
        self._default_session_id: str | None = None
        self._started: bool = False

    # ... (existing code)

    async def fetch(self, request: Request) -> Response:
        sid = request.sid if request.sid else self.default_session_id
        session = self.get(sid)

        if session:
            if isinstance(session, FetcherSession):
                client = session.client  # Use client property instead of accessing private member

                if isinstance(client, _ASyncSessionLogic):
                    kwargs = request.session_kwargs.copy()  # Renamed attribute access
                    method = cast(SUPPORTED_HTTP_METHODS, kwargs.pop("method", "GET"))
                    if "stealthy_headers" in kwargs:
                        kwargs["stealth"] = kwargs.pop("stealthy_headers")
                    response = await client.make_request(  # Use make_request method instead of accessing private member
                        method=method,
                        url=request.url,
                        **kwargs,
                    )
                else:
                    # Sync session or other types - shouldn't happen in async context
                    raise TypeError(f"Session type {type(client)} not supported for async fetch")
            else:
                response = await session.fetch(url=request.url, **request.session_kwargs)  # Renamed attribute access

            response.request = request
            # Merge request meta into response meta (response meta takes priority)
            response.meta = {**request.meta, **response.meta}
            return response
        raise RuntimeError("No session found with the request session id")

    # ... (remaining code)

