    async def make_request(
        *args,
        **kwargs
    ):
        normalized_proxy_auth = _normalize_credentials(kwargs.pop("proxy_auth", None))
        normalized_auth = _normalize_credentials(kwargs.pop("auth", None))

        request_kwargs = {
            "auth": normalized_auth,
            "proxy": kwargs.pop("proxy", None),
            "http3": kwargs.pop("http3", False),
            "verify": kwargs.pop("verify", True),
            "params": kwargs.pop("params", None),
            "headers": kwargs.pop("headers", None),
            "cookies": kwargs.pop("cookies", None),
            "timeout": kwargs.pop("timeout", 30),
            "retries": kwargs.pop("retries", 3),
            "proxy_auth": normalized_proxy_auth,
            "retry_delay": kwargs.pop("retry_delay", 1),
            "impersonate": kwargs.pop("impersonate", "chrome"),
            "max_redirects": kwargs.pop("max_redirects", 30),
            "follow_redirects": kwargs.pop("follow_redirects", "safe"),
            "stealthy_headers": kwargs.pop("stealthy_headers", True),
        }

        if kwargs.get("method") != "GET":
            request_kwargs.update({"data": kwargs.pop("data", None), "json": kwargs.pop("json", None)})

        async with FetcherSession() as session:
            page = getattr(session, kwargs.pop("method").lower())(*args, **request_kwargs)
            return _translate_response(page, kwargs.pop("extraction_type", "markdown"), kwargs.pop("css_selector", None), kwargs.pop("main_content_only", True))
