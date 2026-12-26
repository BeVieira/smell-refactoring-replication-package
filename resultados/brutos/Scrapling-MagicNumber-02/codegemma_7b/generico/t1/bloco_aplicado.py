    from typing import Annotated, Dict, Optional

    from fetcher import FetcherSession, FollowRedirects, ResponseModel

    SUPPORTED_HTTP_METHODS = ("GET", "POST", "PUT", "DELETE", "PATCH")
    extraction_types = ("markdown", "html", "json", "text")

    class RequestMaker:
        @staticmethod
        async def make_request(
            url: Annotated[str, Field(description="URL to fetch.")],
            method: Annotated[SUPPORTED_HTTP_METHODS, Field(description="HTTP method.")] = "GET",
            # ... remaining fields and logic
        ) -> ResponseModel:
            """Make an HTTP request without JavaScript. Suitable for low-to-mid protection."""
            # ... refactored logic here
            return _translate_response(page, extraction_type, css_selector, main_content_only)
