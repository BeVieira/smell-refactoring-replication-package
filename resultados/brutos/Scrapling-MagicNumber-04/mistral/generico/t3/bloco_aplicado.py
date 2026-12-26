    async def browser_fetch(
        self,
        url,
        session_id,
        extraction_type="markdown",
        css_selector=None,
        main_content_only=True,
        wait=0,
        timeout=None,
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
        timeout = timeout or 30000
        entry = self._get_session(session_id, expected_type=["stealthy"])
        fetch_params = {
            "wait": wait,
            "timeout": timeout,
            "google_search": google_search,
            "network_idle": network_idle,
            "pierce_shadow": pierce_shadow,
            "load_dom": load_dom,
            "disable_resources": disable_resources,
            "wait_selector": wait_selector,
            "wait_selector_state": wait_selector_state,
            "extra_headers": extra_headers,
            "blocked_domains": blocked_domains,
            "solve_cloudflare": solve_cloudflare,
        }

        if extraction_type == "snapshot":
            return ResponseModel(
                status=page.status, content=[await self._browser_snapshot(session_id, css_selector)], url=page.url
            )

        page = await entry.session.fetch(
            url, **{name: value for name, value in fetch_params.items() if name in _STEALTH_FETCH_KEYS}
        )
        return _translate_response(page, extraction_type, css_selector, main_content_only)
