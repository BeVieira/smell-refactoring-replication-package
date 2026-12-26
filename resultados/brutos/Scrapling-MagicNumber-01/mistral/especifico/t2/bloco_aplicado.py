    async def browser_network_requests(
        self,
        session_id: str,
        url_pattern: Optional[str] = None,
        include_static: bool = False,
        after_id: int = 0,
        limit: int = 50,
        ) -> NetworkRequestsModel:
            network = self._get_session(session_id, ["stealthy"]).session.network
            records = network.search(
                url_pattern=url_pattern, include_static=include_static, after_id=after_id, limit=limit + 1
            )
            shown = records[:limit]
            return NetworkRequestsModel(
                requests=[NetworkRequestInfo.model_validate(record, from_attributes=True) for record in shown],
                next_cursor=shown[-1].meta["network_id"] if shown else max(after_id, network.last_id),
                has_more=len(records) > limit,
                dropped_count=network.dropped_count,
            )
