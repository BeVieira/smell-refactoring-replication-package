    from typing import Optional, Annotated
    from pydantic import Field

    class NetworkRequestsModel:
        requests: list
        next_cursor: int
        has_more: bool
        dropped_count: int

    class NetworkRequestInfo:
        @classmethod
        def model_validate(cls, record, from_attributes=True):
            # Placeholder for actual implementation
            return cls(**record)

    class BrowserSession:
        def __init__(self, session_id, session):
            self.session_id = session_id
            self.session = session

    class Network:
        def __init__(self, last_id, dropped_count):
            self.last_id = last_id
            self.dropped_count = dropped_count

        def search(self, url_pattern, include_static, after_id, limit):
            # Placeholder for actual implementation
            return []

    class Browser:
        def _get_session(self, session_id, features):
            # Placeholder for actual implementation
            return BrowserSession(session_id, session={"network": Network(last_id=0, dropped_count=0)})

        async def browser_network_requests(
            self,
            session_id: Annotated[str, Field(description="Browser session ID.")],
            url_pattern: Annotated[Optional[str], Field(description="Filter URLs by regular expression.")] = None,
            include_static: Annotated[bool, Field(description="Include successful non-API requests too.")] = False,
            after_id: Annotated[int, Field(ge=0, description="Return requests with a higher ID; use next_cursor for more.")] = 0,
            limit: Annotated[int, Field(ge=1, le=200, description="Maximum requests to return.")] = 50,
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
