class ScraplingMCPServer:
    def _get_session(self, session_id: str, expected_type: List[SessionType]) -> _SessionEntry:
        """Look up an active session by ID and validate its type against the allowed types."""
        entry = self._sessions.get(session_id)
        if entry is None:
            raise ValueError(f"Session '{session_id}' not found. Use list_sessions to see active sessions.")
        if not entry.session_type in expected_type:
            raise ValueError(
                f"Session '{session_id}' is a '{entry.session_type}' session, but this tool requires a "
                f"{' or '.join(map(repr, expected_type))} session. Use the matching fetch tool for your session type."
            )
        return entry

    def _register_session(self, session_id: str, session: Any, session_type: SessionType) -> SessionCreatedModel:
        """Store a started session and build its creation receipt."""
        self._sessions[session_id] = _SessionEntry(session=session, session_type=session_type)
        return SessionCreatedModel(session_id=session_id, session_type=session_type)

    async def open_request_session(
        self,
        session_id: Annotated[
            Optional[str], Field(description="Custom ID; a random 12-character hex ID if omitted.")
        ] = None,
        impersonate: Annotated[
            _MCPImpersonateType,
            Field(
                description='Browser/version to impersonate; "chrome" uses the latest supported Chrome profile. Lists pick randomly per attempt; None disables impersonation.'
            ),
        ] = "chrome",
        proxy: Annotated[
            Optional[str | Dict[str, str]],
            Field(description="Proxy URL, or dictionary with server and optional username/password."),
        ] = None,
    ) -> SessionCreatedModel:
        """Open a reusable HTTP session for `session_make_request`, keeping cookies, connections, and request settings."""
        session_id = self._new_session_id(session_id)
        session = FetcherSession(impersonate=impersonate, proxy=proxy)
        return self._register_session(session_id, session, "static")
