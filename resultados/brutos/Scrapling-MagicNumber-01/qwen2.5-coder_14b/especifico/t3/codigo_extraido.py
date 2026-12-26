    async def browser_network_requests(
        self,
        session_id: Annotated[str, Field(description="Browser session ID.")],
        url_pattern: Annotated[Optional[str], Field(description="Filter URLs by regular expression.")] = None,
        include_static: Annotated[bool, Field(description="Include successful non-API requests too.")] = False,
        after_id: Annotated[
            int, Field(ge=0, description="Return requests with a higher ID; use next_cursor for more.")
        ] = 0,
        limit: Annotated[int, Field(ge=1, le=200, description="Maximum requests to return.")] = 50,
    ) -> NetworkRequestsModel:
        """List completed requests across page changes, with IDs and pagination. Recording starts when the browser session opens and closing does not wait for running captures."""
        network = self._get_session(session_id, ["stealthy"]).session.network
        records = network.search(
            url_pattern=url_pattern, include_static=include_static, after_id=after_id, limit=limit + 1
        )
        shown = records[:limit]
        next_cursor = shown[-1].meta["network_id"] if shown else max(after_id, network.last_id)
        has_more = len(records) > limit
        dropped_count = network.dropped_count
        return NetworkRequestsModel(
            requests=[NetworkRequestInfo.model_validate(record, from_attributes=True) for record in shown],
            next_cursor=next_cursor,
            has_more=has_more,
            dropped_count=dropped_count,
        )
