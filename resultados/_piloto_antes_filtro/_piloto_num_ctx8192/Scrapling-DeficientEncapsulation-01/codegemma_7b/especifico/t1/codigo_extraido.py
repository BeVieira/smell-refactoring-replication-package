class ScraplingServer:
    # ... (existing code)

    def _build_server(self, host: str, port: int) -> MCPServer:
        # ... (existing code)

        # Refactored tool registration
        server.add_tool(
            _mcp_tool(self.browser_fetch),
            title="Fetch in browser session",
            description=self.browser_fetch.__doc__,
            structured_output=True,
            annotations=_FETCH_TOOL_ANNOTATIONS,
        )

        return server

    def serve(
        self,
        http: bool,
        host: str,
        port: int,
        allowed_hosts: Sequence[str] = (),
        allow_unauthenticated: bool = False,
    ):
        # ... (existing code)

        # Refactored server initialization
        server = self._build_server(host, port)

        # ... (existing code)
