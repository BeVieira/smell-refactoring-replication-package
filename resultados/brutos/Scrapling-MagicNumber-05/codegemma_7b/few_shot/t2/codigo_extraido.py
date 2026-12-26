    async def session_make_request(self, **kwargs) -> ResponseModel:
        """Make an HTTP request using the session's cookies, connections, impersonation, and proxy. Options apply to this request."""
        entry = self._get_session(kwargs.pop("session_id", None), expected_type=["static"])

        request_kwargs = {
            "auth": _normalize_credentials(kwargs.pop("auth", None)),
            "http3": kwargs.pop("http3", None),
            "verify": kwargs.pop("verify", None),
            "params": kwargs.pop("params", None),
            "headers": kwargs.pop("headers", None),
            "cookies": kwargs.pop("cookies", None),
            "timeout": kwargs.pop("timeout", None),
            "retries": kwargs.pop("retries", None),
            "retry_delay": kwargs.pop("retry_delay", None),
            "max_redirects": kwargs.pop("max_redirects", None),
            "follow_redirects": kwargs.pop("follow_redirects", None),
            "stealthy_headers": kwargs.pop("stealthy_headers", None),
        }

        method = kwargs.pop("method", "GET")
        if method != "GET":
            request_kwargs.update(data=kwargs.pop("data", None), json=kwargs.pop("json", None))

        page = await getattr(entry.session._client, method.lower())(kwargs.pop("url"), **request_kwargs)
        return _translate_response(page, kwargs.pop("extraction_type"), kwargs.pop("css_selector"), kwargs.pop("main_content_only"))
