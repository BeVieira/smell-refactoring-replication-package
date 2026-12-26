    async def session_make_request(
        self,
        url: Annotated[str, Field(description="URL to fetch.")],
        session_id: Annotated[str, Field(description="HTTP session ID from `open_request_session`.")],
        method: Annotated[SUPPORTED_HTTP_METHODS, Field(description="HTTP method.")],
        extraction_type: Annotated[extraction_types, Field(description="Content output format.")],
        css_selector: Annotated[Optional[str], Field(description="Select matching elements after `main_content_only` filtering.")],
        main_content_only: Annotated[bool, Field(description="Sanitize <body> content before selection; False uses the full document.")],
        *args,
        **kwargs
    ):
        kwargs["params"] = kwargs.get("params", None)
        kwargs["data"] = kwargs.get("data", None) if method != "GET" else None
        kwargs["json"] = kwargs.get("json", None) if method != "GET" else None
        kwargs["headers"] = kwargs.get("headers", None)
        kwargs["cookies"] = kwargs.get("cookies", None)
        kwargs["timeout"] = kwargs.get("timeout", 30)
        kwargs["follow_redirects"] = kwargs.get("follow_redirects", "safe")
        kwargs["max_redirects"] = kwargs.get("max_redirects", 30)
        kwargs["retries"] = kwargs.get("retries", 3)
        kwargs["retry_delay"] = kwargs.get("retry_delay", 1)
        kwargs["auth"] = kwargs.get("auth", None)
        kwargs["verify"] = kwargs.get("verify", True)
        kwargs["http3"] = kwargs.get("http3", False)
        kwargs["stealthy_headers"] = kwargs.get("stealthy_headers", True)

        entry = self._get_session(session_id, expected_type=["static"])

        request_kwargs = {
            **kwargs,
            "auth": _normalize_credentials(kwargs.get("auth")),
        }

        page = await getattr(entry.session._client, method.lower())(url, **request_kwargs)
        return _translate_response(page, extraction_type, css_selector, main_content_only)
