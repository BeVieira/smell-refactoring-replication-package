    from typing import Any, Dict, List, Mapping, Optional
    from pydantic import Annotated, Field

    class RequestConfig:
        def __init__(self, **kwargs):
            self.__dict__.update(kwargs)

        def update(self, **kwargs):
            self.__dict__.update(kwargs)

    DEFAULT_TIMEOUT = 30
    DEFAULT_MAX_REDIRECTS = 30
    DEFAULT_RETRIES = 3

    async def session_make_request(
        self,
        url: Annotated[str, Field(description="URL to fetch.")],
        session_id: Annotated[str, Field(description="HTTP session ID from `open_request_session`.")],
        method: Annotated[SUPPORTED_HTTP_METHODS, Field(description="HTTP method.")] = "GET",
        extraction_type: Annotated[extraction_types, Field(description="Content output format.")] = "markdown",
        css_selector: Annotated[
            Optional[str], Field(description="Select matching elements after `main_content_only` filtering.")
        ] = None,
        main_content_only: Annotated[
            bool, Field(description="Sanitize <body> content before selection; False uses the full document.")
        ] = True,
        params: Annotated[Optional[Dict], Field(description="Query parameters.")] = None,
        data: Annotated[Optional[Dict[str, str] | str], Field(description="Form or raw body; ignored for GET.")] = None,
        json: Annotated[Optional[Dict | List], Field(description="JSON body; ignored for GET.")] = None,
        headers: Annotated[Optional[Mapping[str, Optional[str]]], Field(description="Request headers.")] = None,
        cookies: Annotated[Optional[Dict[str, str]], Field(description="Request cookies.")] = None,
        timeout: Annotated[Optional[int | float], Field(description="Timeout in seconds.")] = DEFAULT_TIMEOUT,
        follow_redirects: Annotated[
            FollowRedirects,
            Field(
                description='"safe" blocks redirects to private/internal IPs; True allows all; False disables redirects.'
            ),
        ] = "safe",
        max_redirects: Annotated[int, Field(description="Redirect limit; -1 means unlimited.")] = DEFAULT_MAX_REDIRECTS,
        retries: Annotated[
            Optional[int], Field(description="Maximum attempts, including the first; None or values below 1 send once.")
        ] = DEFAULT_RETRIES,
        retry_delay: Annotated[Optional[int], Field(description="Seconds between retries.")] = 1,
        auth: Annotated[
            Optional[Dict[str, str]], Field(description='Basic auth: {"username": ..., "password": ...}.')
        ] = None,
        verify: Annotated[Optional[bool], Field(description="Verify TLS certificates.")] = True,
        http3: Annotated[
            Optional[bool], Field(description="Use HTTP/3; may conflict with browser impersonation.")
        ] = False,
        stealthy_headers: Annotated[
            Optional[bool],
            Field(description="Fill missing browser headers and use a Google referer if none was supplied."),
        ] = True,
    ) -> ResponseModel:
        """Make an HTTP request using the session's cookies, connections, impersonation, and proxy. Options apply to this request."""
        entry = self._get_session(session_id, expected_type=["static"])

        request_config = RequestConfig(
            auth=_normalize_credentials(auth),
            http3=http3,
            verify=verify,
            params=params,
            headers=headers,
            cookies=cookies,
            timeout=timeout,
            retries=retries,
            retry_delay=retry_delay,
            max_redirects=max_redirects,
            follow_redirects=follow_redirects,
            stealthy_headers=stealthy_headers,
        )
        if method != "GET":
            request_config.update(data=data, json=json)

        page = await getattr(entry.session._client, method.lower())(url, **request_config.__dict__)
        return _translate_response(page, extraction_type, css_selector, main_content_only)
