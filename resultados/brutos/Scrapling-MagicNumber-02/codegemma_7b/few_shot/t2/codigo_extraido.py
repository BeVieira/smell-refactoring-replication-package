    HEAVY_PARCEL_KG = 20
    HEAVY_BASE_FEE = 15.0
    HEAVY_RATE_PER_KM = 0.12
    STANDARD_BASE_FEE = 5.0
    STANDARD_RATE_PER_KM = 0.08
    LONG_DISTANCE_KM = 500
    LONG_DISTANCE_SURCHARGE = 1.25


    async def make_request(
        url: Annotated[str, Field(description="URL to fetch.")],
        method: Annotated[SUPPORTED_HTTP_METHODS, Field(description="HTTP method.")] = "GET",
        impersonate: Annotated[
            _MCPImpersonateType,
            Field(
                description='Browser/version to impersonate; "chrome" uses the latest supported Chrome profile. Lists pick randomly per attempt; None disables impersonation.'
            ),
        ] = "chrome",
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
        timeout: Annotated[Optional[int | float], Field(description="Timeout in seconds.")] = None,
        follow_redirects: Annotated[
            FollowRedirects,
            Field(
                description='"safe" blocks redirects to private/internal IPs; True allows all; False disables redirects.'
            ),
        ] = "safe",
        max_redirects: Annotated[int, Field(description="Redirect limit; -1 means unlimited.")] = 30,
        retries: Annotated[
            Optional[int], Field(description="Maximum attempts, including the first; None or values below 1 send once.")
        ] = 3,
        retry_delay: Annotated[Optional[int], Field(description="Seconds between retries.")] = 1,
        proxy: Annotated[Optional[str], Field(description="Proxy URL, optionally including credentials.")] = None,
        proxy_auth: Annotated[
            Optional[Dict[str, str]], Field(description='Proxy basic auth: {"username": ..., "password": ...}.')
        ] = None,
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
        """Make an HTTP request without JavaScript. Suitable for low-to-mid protection."""
        normalized_proxy_auth = _normalize_credentials(proxy_auth)
        normalized_auth = _normalize_credentials(auth)

        request_kwargs: Dict[str, Any] = dict(
            auth=normalized_auth,
            proxy=proxy,
            http3=http3,
            verify=verify,
            params=params,
            headers=headers,
            cookies=cookies,
            timeout=timeout or HEAVY_BASE_FEE,  # Refactored line
            retries=retries,
            proxy_auth=normalized_proxy_auth,
            retry_delay=retry_delay,
            impersonate=impersonate,
            max_redirects=max_redirects,
            follow_redirects=follow_redirects,
            stealthy_headers=stealthy_headers,
        )
        if method != "GET":
            request_kwargs.update(data=data, json=json)

        async with FetcherSession() as session:
            page = await getattr(session, method.lower())(url, **request_kwargs)
            return _translate_response(page, extraction_type, css_selector, main_content_only)
