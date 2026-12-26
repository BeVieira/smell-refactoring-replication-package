    from pydantic import Annotated, Field
    from typing import Optional, List, Union
    from fastapi import HTTP_VERSION_ALPHA
    from fastapi.responses import JSONResponse
    from fastapi.encoders import jsonable_encoder
    from fastapi.requests import Request
    from fastapi.responses import Response
    from requests_html import HTMLSession
    from re import compile
    from collections import namedtuple
    from math import min

    NetworkRequestInfo = namedtuple("NetworkRequestInfo", ["id", "url", "method", "status_code", "headers", "content"])

    class NetworkRequestsModel:
        requests: List[NetworkRequestInfo]
        next_cursor: Optional[int]
        has_more: bool
        dropped_count: int

        def __init__(self, requests: List[NetworkRequestInfo], next_cursor: Optional[int] = None,
                     has_more: bool = False, dropped_count: int = 0):
            self.requests = requests
            self.next_cursor = next_cursor
            self.has_more = has_more
            self.dropped_count = dropped_count

    def get_limit(limit: int) -> int:
        return min(limit, 50)

    async def browser_network_requests(
        session_id: str,
        url_pattern: Optional[str] = None,
        include_static: bool = False,
        after_id: int = 0,
        limit: int = 50,
    ):
        session = HTMLSession()
        network = session.get(f"{session.base_url}/session/{session_id}/networkEntries", headers={"User-Agent": HTTP_VERSION_ALPHA})
        network.raise_for_status()

        network_data = jsonable_encoder(network.json())
        records = [
            NetworkRequestInfo(*record["request"])
            for record in network_data["value"]
            if (url_pattern is None or compile(url_pattern).match(record["request"]["url"]))
            and (record["request"]["id"] > after_id)
        ]

        shown = records[:get_limit(limit)]
        response = NetworkRequestsModel(requests=shown, next_cursor=shown[-1].id if shown else network_data["nextCursor"],
                                         has_more=len(records) > get_limit(limit), dropped_count=network_data["droppedCount"])

        return response
