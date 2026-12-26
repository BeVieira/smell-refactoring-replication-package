    async def browser_network_requests(
        self,
        session_id: str,
        url_pattern: Optional[str] = None,
        include_static: bool = False,
        after_id: int = 0,
        limit: int = None,
    ) -> NetworkRequestsModel:
        network = self._get_session(session_id, ["stealthy"]).session.network
        requested_limit = limit if limit else network.last_id - after_id
        records = network.search(
            url_pattern=url_pattern, include_static=include_static, after_id=after_id, limit=requested_limit
        )
        shown = records[:requested_limit]
        return NetworkRequestsModel(
            requests=[NetworkRequestInfo.model_validate(record, from_attributes=True) for record in shown],
            next_cursor=shown[-1].meta["network_id"] if shown else max(after_id, network.last_id),
            has_more=len(records) > requested_limit,
            dropped_count=network.dropped_count,
        )
