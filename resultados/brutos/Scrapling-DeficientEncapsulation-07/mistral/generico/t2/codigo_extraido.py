from typing import Any, Dict, Set, TypeVar, Union
from collections.abc import Callable
from concurrent.futures import Lock
from abc import ABC, abstractmethod

Session = TypeVar("Session")
Request = TypeVar("Request")
Response = TypeVar("Response")

class SessionInstance(ABC):
    @abstractmethod
    async def __aenter__(self) -> "SessionInstance":
        pass

    @abstractmethod
    async def __aexit__(self, *exc) -> None:
        pass

    @property
    @abstractmethod
    def _is_alive(self) -> bool:
        pass

class SessionManager:
    def __init__(self) -> None:
        self._sessions: Dict[str, SessionInstance] = {}
        self._default_session_id: Union[str, None] = None
        self._started: bool = False
        self._lazy_sessions: Set[str] = set()
        self._lazy_lock = Lock()

    def add(self, session: SessionInstance, *, session_id: str = None, default: bool = False, lazy: bool = False) -> "SessionManager":
        if session_id is None:
            session_id = str(hash(id(session)))

        if session_id in self._sessions:
            raise ValueError(f"Session '{session_id}' already registered")

        self._sessions[session_id] = session

        if default or self._default_session_id is None:
            self._default_session_id = session_id

        if lazy:
            self._lazy_sessions.add(session_id)

        return self

    def remove(self, session_id: str) -> None:
        _ = self.pop(session_id)

    def pop(self, session_id: str) -> SessionInstance:
        if session_id not in self._sessions:
            raise KeyError(f"Session '{session_id}' not found")

        session = self._sessions.pop(session_id)
        if session_id in self._lazy_sessions:
            self._lazy_sessions.remove(session_id)

        if session and self._default_session_id == session_id:
            self._default_session_id = next(iter(self._sessions), None)

        return session

    @property
    def default_session_id(self) -> Union[str, None]:
        if self._default_session_id is None:
            raise RuntimeError("No sessions registered")
        return self._default_session_id

    @property
    def session_ids(self) -> List[str]:
        return list(self._sessions.keys())

    def get(self, session_id: str) -> SessionInstance:
        if session_id not in self._sessions:
            available = ", ".join(self._sessions.keys())
            raise KeyError(f"Session '{session_id}' not found. Available: {available}")
        return self._sessions[session_id]

    async def start(self) -> None:
        if self._started:
            return

        for session in self._sessions.values():
            if session not in self._lazy_sessions and not session._is_alive:
                await session.__aenter__()

        self._started = True

    async def close(self) -> None:
        for session in self._sessions.values():
            if session in self._lazy_sessions and not session._is_alive:
                continue
            _ = await session.__aexit__(None, None, None)

        self._started = False

    async def fetch(self, request: Request) -> Response:
        session = self.get(self.default_session_id)

        if session:
            if session in self._lazy_sessions and not session._is_alive:
                async with self._lazy_lock:
                    if not session._is_alive:
                        await session.__aenter__()

            if isinstance(session, FetcherSession):
                client = session._client

                if isinstance(client, _ASyncSessionLogic):
                    kwargs = request._session_kwargs.copy()
                    method = cast(Callable[[], Request], kwargs.pop("method", lambda: request))()
                    if "stealthy_headers" in kwargs:
                        # Same mapping as the public session methods (`get`, `post`, ...), so it doesn't reach curl_cffi
                        kwargs["stealth"] = kwargs.pop("stealthy_headers")
                    response = await client._make_request(
                        method=method,
                        url=request.url,
                        **kwargs,
                    )
                else:
                    # Sync session or other types - shouldn't happen in async context
                    raise TypeError(f"Session type {type(client)} not supported for async fetch")
            else:
                response = await session.fetch(url=request.url, **request._session_kwargs)

            response.request = request
            # Merge request meta into response meta (response meta takes priority)
            response.meta = {**request.meta, **response.meta}
            return response
        raise RuntimeError("No session found with the request session id")

    async def __aenter__(self) -> "SessionManager":
        await self.start()
        return self

    async def __aexit__(self, *exc) -> None:
        await self.close()

    def __contains__(self, session_id: str) -> bool:
        """Check if a session ID is registered."""
        return session_id in self._sessions

    def __len__(self) -> int:
        """Number of registered sessions."""
        return len(self._sessions)
