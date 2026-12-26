    async def browser_fetch(
        self,
        url,
        session_id,
        extraction_type="markdown",
        css_selector=None,
        main_content_only=True,
        wait=0,
        timeout=30000,
        google_search=True,
        network_idle=False,
        load_dom=True,
        disable_resources=False,
        wait_selector=None,
        wait_selector_state="attached",
        extra_headers=None,
        blocked_domains=None,
        solve_cloudflare=False,
        pierce_shadow=False,
    ):
        timeout_const = 30000

        fetch_params = {
            name: value
            for name, value in locals().items()
            if name in _STEALTH_FETCH_KEYS
            and value is not self
            and value is not session_id
            and value is not extraction_type
            and value is not css_selector
            and value is not main_content_only
            and value is not wait
            and value is not timeout
            and value is not google_search
            and value is not network_idle
            and value is not load_dom
            and value is not disable_resources
            and value is not wait_selector
            and value is not wait_selector_state
            and value is not extra_headers
            and value is not blocked_domains
            and value is not solve_cloudflare
            and value is not pierce_shadow
        }

        entry = self._get_session(session_id, expected_type=["stealthy"])
        page = await entry.session.fetch(url, **fetch_params)
        if extraction_type == "snapshot":
            return ResponseModel(
                status=page.status, content=[await self._browser_snapshot(session_id, css_selector)], url=page.url
            )
        return _translate_response(page, extraction_type, css_selector, main_content_only)
