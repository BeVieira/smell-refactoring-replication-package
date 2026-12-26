from typing import Any, Dict, Set, TypeVar, Union
from collections.abc import Callable
from concurrent.futures import Lock
from abc import ABC, abstractmethod

Session = TypeVar("Session")
Request = TypeVar("Request")
Response = TypeVar("Response")

class SessionInterface(ABC):
    @abstractmethod
    async def fetch(self, url: str, **kwargs: Any) -> Response:
        pass

class SessionManager:
    class _SessionWrapper(ABC):
        @property
        @abstractmethod
        def _is_alive(self) -> bool:
            pass

        async def start(self) -> None:
            pass

        async def close(self) -> None:
            pass

    class _Session(SessionWrapper):
        def __init__(self, session: SessionInterface):
            self._session = session

        async def fetch(self, *args, **kwargs):
            return await self._session.fetch(*args, **kwargs)

        @property
        def _is_alive(self) -> bool:
            return self._session._is_alive

    def __init__(self) -> None:
        self._sessions: Dict[str, SessionManager._Session] = {}
        self._default_session: Union[str, None] = None
        self._started: bool = False
        self._lazy_sessions: Set[str] = set()
        self._lazy_lock = Lock()

    def add(self, session_id: str, session: SessionInterface, *, default: bool = False, lazy: bool = False) -> "SessionManager":
        """Register a session instance.

        :param session_id: Name to reference this session in requests
        :param session: Your pre-configured session instance
        :param default: If True, this becomes the default session
        :param lazy: If True, the session will be started only when a request uses its ID.
        """
        if session_id in self._sessions:
            raise ValueError(f"Session '{session_id}' already registered")

        self._sessions[session_id] = self._Session(session)

        if default or self._default_session is None:
            self._default_session = session_id

        if lazy:
            self._lazy_sessions.add(session_id)

        return self

    def remove(self, session_id: str) -> None:
        """Removes a session.

        :param session_id: ID of session to remove
        """
        _ = self.pop(session_id)

    def pop(self, session_id: str) -> SessionInterface:
        if session_id not in self._sessions:
            raise KeyError(f"Session '{session_id}' not found")

        session = self._sessions.pop(session_id)
        if session_id in self._lazy_sessions:
            self._lazy_sessions.remove(session_id)

        if session and self._default_session == session_id:
            self._default_session = next(iter(self._sessions), None)

        return session._session

    @property
    def default_session(self) -> Union[str, None]:
        if self._default_session is None:
            raise RuntimeError("No sessions registered")
        return self._default_session

    @property
    def session_ids(self) -> list[str]:
        return list(self._sessions.keys())

    def get(self, session_id: str) -> SessionInterface:
        if session_id not in self._sessions:
            available = ", ".join(self._sessions.keys())
            raise KeyError(f"Session '{session_id}' not found. Available: {available}")
        return self._sessions[session_id]

    async def start(self) -> None:
        """Start all sessions that aren't already alive."""
        if self._started:
            return

        for sid, session in self._sessions.items():
            if sid not in self._lazy_sessions and not session._is_alive:
                await session.start()

        self._started = True

    async def close(self) -> None:
        """Close all registered sessions."""
        for sid, session in self._sessions.items():
            if sid in self._lazy_sessions and not session._is_alive:
                continue
            await session.close()

        self._started = False

    async def fetch(self, request: Request) -> Response:
        sid = request.sid if request.sid else self.default_session
        session = self.get(sid)

        if session:
            if sid in self._lazy_sessions and not session._is_alive:
                async with self._lazy_lock:
                    if not session._is_alive:
                        await session.start()

            response = await session.fetch(url=request.url, **request._session_kwargs)
        else:
            raise RuntimeError("No session found with the request session id")

        response.request = request
        # Merge request meta into response meta (response meta takes priority)
        response.meta = {**request.meta, **response.meta}
        return response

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
