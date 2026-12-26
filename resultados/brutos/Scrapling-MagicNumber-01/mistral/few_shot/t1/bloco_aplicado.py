    MIN_LIMIT = 1
    MAX_LIMIT = 200
    ADDITIONAL_REQUEST = 1

    async def browser_network_requests(
        self,
        session_id: Annotated[str, Field(description="Browser session ID.")],
        url_pattern: Annotated[Optional[str], Field(description="Filter URLs by regular expression.")] = None,
        include_static: Annotated[bool, Field(description="Include successful non-API requests too.")] = False,
        after_id: Annotated[
            int, Field(ge=0, description="Return requests with a higher ID; use next_cursor for more.")
        ] = 0,
        limit: Annotated[int, Field(ge=MIN_LIMIT, le=MAX_LIMIT, description="Maximum requests to return.")] = ADDITIONAL_REQUEST,
    ):
        network = self._get_session(session_id, ["stealthy"]).session.network
        records = network.search(
            url_pattern=url_pattern, include_static=include_static, after_id=after_id, limit=limit + ADDITIONAL_REQUEST
        )
        shown = records[:limit]
        return NetworkRequestsModel(
            requests=[NetworkRequestInfo.model_validate(record, from_attributes=True) for record in shown],
            next_cursor=shown[-1].meta["network_id"] if shown else network.last_id,
            has_more=len(records) > limit,
            dropped_count=network.dropped_count,
        )
