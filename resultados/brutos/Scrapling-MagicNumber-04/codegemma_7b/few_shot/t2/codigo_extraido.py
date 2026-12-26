    _STEALTH_FETCH_KEYS = {
        "wait",
        "timeout",
        "google_search",
        "network_idle",
        "pierce_shadow",
        "load_dom",
        "disable_resources",
        "wait_selector",
        "wait_selector_state",
        "extra_headers",
        "blocked_domains",
        "solve_cloudflare",
    }


    async def browser_fetch(
        self,
        url: Annotated[str, Field(description="URL to fetch.")],
        session_id: Annotated[str, Field(description="Browser session ID.")],
        extraction_type: Annotated[
            SessionExtractionType, Field(description="Content output format; snapshots include element bounding boxes.")
        ] = "markdown",
        css_selector: Annotated[
            Optional[str],
            Field(description="Select after `main_content_only` filtering; snapshots require exactly one match."),
        ] = None,
        main_content_only: Annotated[
            bool,
            Field(description="Sanitize <body> before selection; False uses the full document. Ignored for snapshots."),
        ] = True,
        **fetch_params: Annotated[int | float | bool | str | None, Field(description="Fetch options.")]
    ) -> ResponseModel:
        """Fetch a URL in an open stealthy browser session. Options apply only to this request."""
        entry = self._get_session(session_id, expected_type=["stealthy"])
        page = await entry.session.fetch(
            url, **{name: value for name, value in fetch_params.items() if name in _STEALTH_FETCH_KEYS}
        )
        if extraction_type == "snapshot":
            return ResponseModel(
                status=page.status, content=[await self._browser_snapshot(session_id, css_selector)], url=page.url
            )
        return _translate_response(page, extraction_type, css_selector, main_content_only)

