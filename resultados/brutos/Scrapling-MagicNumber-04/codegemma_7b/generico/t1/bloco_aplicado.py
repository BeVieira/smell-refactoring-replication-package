    from typing import Annotated, Dict, Optional, Set

    from pydantic import Field

    from .models import ResponseModel, SessionExtractionType, SelectorWaitStates


    class BrowserFetcher:
        def fetch(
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
            wait: Annotated[
                int | float, Field(description="Extra milliseconds after the page is ready, before returning.")
            ] = 0,
            timeout: Annotated[
                int | float, Field(description="Navigation and page-operation timeout in milliseconds.")
            ] = 30000,
            google_search: Annotated[
                bool, Field(description="Set a Google referer, overriding any supplied referer.")
            ] = True,
            network_idle: Annotated[
                bool, Field(description="Try to wait for 500 ms without network activity; continue if the wait fails.")
            ] = False,
            load_dom: Annotated[bool, Field(description="Wait for DOMContentLoaded.")] = True,
            disable_resources: Annotated[
                bool,
                Field(
                    description="Block font, image, media, beacon, object, imageset, texttrack, websocket, csp_report, and stylesheet requests."
                ),
            ] = False,
            wait_selector: Annotated[
                Optional[str], Field(description="Wait for the first CSS match; continue if the wait fails.")
            ] = None,
            wait_selector_state: Annotated[
                SelectorWaitStates, Field(description="Target state of `wait_selector`.")
            ] = "attached",
            extra_headers: Annotated[Optional[Dict[str, str]], Field(description="Additional request headers.")] = None,
            blocked_domains: Annotated[
                Optional[Set[str]], Field(description="Block requests to these domains and their subdomains.")
            ] = None,
            solve_cloudflare: Annotated[
                bool, Field(description="Attempt to solve Cloudflare Turnstile/interstitial challenges.")
            ] = False,
            pierce_shadow: Annotated[
                bool, Field(description="Include open Shadow DOM content; ignored for snapshots.")
            ] = False,
        ) -> ResponseModel:
            """Fetch a URL in an open stealthy browser session. Options apply only to this request."""
            entry = self._get_session(session_id, expected_type=["stealthy"])
            fetch_params = dict(
                wait=wait,
                timeout=timeout,
                google_search=google_search,
                network_idle=network_idle,
                pierce_shadow=pierce_shadow,
                load_dom=load_dom,
                disable_resources=disable_resources,
                wait_selector=wait_selector,
                wait_selector_state=wait_selector_state,
                extra_headers=extra_headers,
                blocked_domains=blocked_domains,
                solve_cloudflare=solve_cloudflare,
            )
            page = await entry.session.fetch(
                url, **{name: value for name, value in fetch_params.items() if name in _STEALTH_FETCH_KEYS}
            )
            if extraction_type == "snapshot":
                return ResponseModel(
                    status=page.status, content=[await self._browser_snapshot(session_id, css_selector)], url=page.url
                )
            return _translate_response(page, extraction_type, css_selector, main_content_only)
