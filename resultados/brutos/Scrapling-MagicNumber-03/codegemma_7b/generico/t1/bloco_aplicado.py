    from typing import Annotated, Optional, Sequence

    from playwright.sync_api import SetCookieParam, SelectorWaitStates

    from .utils import _translate_response
    from .stealthy_session import AsyncStealthySession


    class BrowserFetcher:
        async def fetch_page(
            self,
            url: Annotated[str, Field(description="URL to fetch.")],
            extraction_type: Annotated[extraction_types, Field(description="Content output format.")] = "markdown",
            css_selector: Annotated[
                Optional[str], Field(description="Select matching elements after `main_content_only` filtering.")
            ] = None,
            main_content_only: Annotated[
                bool, Field(description="Sanitize <body> content before selection; False uses the full document.")
            ] = True,
            headless: Annotated[bool, Field(description="Hide the browser window.")] = True,
            google_search: Annotated[
                bool, Field(description="Set a Google referer, overriding any supplied referer.")
            ] = True,
            real_chrome: Annotated[bool, Field(description="Use locally installed Chrome.")] = False,
            wait: Annotated[
                int | float, Field(description="Extra milliseconds after the page is ready, before returning.")
            ] = 0,
            proxy: Annotated[
                Optional[str | Dict[str, str]],
                Field(description="Proxy URL, or dictionary with server and optional username/password."),
            ] = None,
            timezone_id: Annotated[
                str | None, Field(description="Browser timezone; uses the system timezone if omitted.")
            ] = None,
            locale: Annotated[
                str | None,
                Field(description="Browser language, Accept-Language, and formatting locale; system default if omitted."),
            ] = None,
            extra_headers: Annotated[Optional[Dict[str, str]], Field(description="Additional request headers.")] = None,
            useragent: Annotated[
                Optional[str],
                Field(description="User-Agent override; otherwise generated in headless mode, native in headful mode."),
            ] = None,
            hide_canvas: Annotated[bool, Field(description="Add noise to canvas operations.")] = False,
            executable_path: Annotated[
                Optional[str],
                Field(description="Absolute Chromium-compatible executable path; overrides the server default."),
            ] = None,
            timeout: Annotated[
                int | float, Field(description="Navigation and page-operation timeout in milliseconds.")
            ] = 30000,
            disable_resources: Annotated[
                bool,
                Field(
                    description="Block font, image, media, beacon, object, imageset, texttrack, websocket, csp_report, and stylesheet requests."
                ),
            ] = False,
            wait_selector: Annotated[
                Optional[str], Field(description="Wait for the first CSS match; continue if the wait fails.")
            ] = None,
            cookies: Annotated[
                Sequence[SetCookieParam] | None, Field(description="Initial cookies as Playwright cookie dictionaries.")
            ] = None,
            network_idle: Annotated[
                bool, Field(description="Try to wait for 500 ms without network activity; continue if the wait fails.")
            ] = False,
            wait_selector_state: Annotated[
                SelectorWaitStates, Field(description="Target state of `wait_selector`.")
            ] = "attached",
            block_webrtc: Annotated[bool, Field(description="Disable non-proxied WebRTC UDP to reduce IP leaks.")] = False,
            allow_webgl: Annotated[bool, Field(description="Enable WebGL; disabling it can trigger bot detection.")] = True,
            solve_cloudflare: Annotated[
                bool, Field(description="Attempt to solve Cloudflare Turnstile/interstitial challenges before returning.")
            ] = False,
            additional_args: Annotated[
                Optional[Dict], Field(description="Browser context options that override Scrapling settings.")
            ] = None,
            pierce_shadow: Annotated[bool, Field(description="Include open Shadow DOM content.")] = False,
        ) -> ResponseModel:
            """Fetch a page with a stealth browser and JavaScript rendering."""
            async with AsyncStealthySession(
                wait=wait,
                proxy=proxy,
                locale=locale,
                timeout=timeout,
                cookies=cookies,
                headless=headless,
                block_ads=True,
                max_pages=1,
                useragent=useragent,
                timezone_id=timezone_id,
                real_chrome=real_chrome,
                hide_canvas=hide_canvas,
                allow_webgl=allow_webgl,
                network_idle=network_idle,
                pierce_shadow=pierce_shadow,
                block_webrtc=block_webrtc,
                wait_selector=wait_selector,
                google_search=google_search,
                extra_headers=extra_headers,
                executable_path=self._resolve_executable_path(executable_path),
                additional_args=additional_args,
                solve_cloudflare=solve_cloudflare,
                disable_resources=disable_resources,
                wait_selector_state=wait_selector_state,
            ) as session:
                page = await session.fetch(url)

            return _translate_response(page, extraction_type, css_selector, main_content_only)
