    from typing import Any, Dict, Mapping, Optional

    from requests import Response

    class HttpSession:
        async def make_request(self, url: str, method: str = "GET", **kwargs) -> Response:
            """Make an HTTP request using the session's cookies, connections, impersonation, and proxy. Options apply to this request."""
            request_kwargs: Dict[str, Any] = {
                "auth": kwargs.get("auth"),
                "http3": kwargs.get("http3"),
                "verify": kwargs.get("verify"),
                "params": kwargs.get("params"),
                "headers": kwargs.get("headers"),
                "cookies": kwargs.get("cookies"),
                "timeout": kwargs.get("timeout"),
                "retries": kwargs.get("retries"),
                "retry_delay": kwargs.get("retry_delay"),
                "max_redirects": kwargs.get("max_redirects"),
                "follow_redirects": kwargs.get("follow_redirects"),
                "stealthy_headers": kwargs.get("stealthy_headers"),
            }
            if method != "GET":
                request_kwargs.update({"data": kwargs.get("data"), "json": kwargs.get("json")})

            page = await self._client.request(method, url, **request_kwargs)
            return page
