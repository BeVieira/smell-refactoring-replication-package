class ScraplingMCPServer:
    def __init__(self, executable_path: Optional[str] = None, auth_token: Optional[str] = None):
        self._sessions: Dict[str, _SessionEntry] = {}
        self._executable_path = executable_path or environ.get(MCP_EXECUTABLE_PATH_ENV) or None
        self._auth_token = auth_token or environ.get(MCP_AUTH_TOKEN_ENV) or None

    def _resolve_executable_path(self, executable_path: Optional[str]) -> Optional[str]:
        return executable_path or self._executable_path

    def _get_session(self, session_id: str, expected_type: List[SessionType]) -> _SessionEntry:
        ...

    def _new_session_id(self, session_id: Optional[str]) -> str:
        ...

    def _register_session(self, session_id: str, session: Any, session_type: SessionType) -> SessionCreatedModel:
        ...

    async def browser_open(
        self,
        session_id: Annotated[
            Optional[str], Field(description="Custom ID; a random 12-character hex ID if omitted.")
        ] = None,
        headless: Annotated[bool, Field(description="Hide the browser window.")] = True,
        real_chrome: Annotated[bool, Field(description="Use locally installed Chrome.")] = False,
        timezone_id: Annotated[
            str | None,
            Field(description="Browser timezone; uses the system timezone if omitted.")
        ] = None,
        locale: Annotated[
            str | None,
            Field(description="Browser language, Accept-Language, and formatting locale; system default if omitted."),
        ] = None,
        useragent: Annotated[
            Optional[str],
            Field(description="User-Agent override; otherwise generated in headless mode, native in headful mode."),
        ] = None,
        proxy: Annotated[
            Optional[str | Dict[str, str]],
            Field(description="Proxy URL, or dictionary with server and optional username/password."),
        ] = None,
        cdp_url: Annotated[
            Optional[str],
            Field(
                description="Connect to an existing Chromium browser over CDP; browser launch settings do not apply."
            ),
        ] = None,
        new_context: Annotated[
            bool,
            Field(
                description="With cdp_url, create and close a separate context. False reuses and preserves the default context, ignoring useragent, locale, timezone_id, proxy and additional_args."
            ),
        ] = True,
        executable_path: Annotated[
            Optional[str],
            Field(description="Absolute Chromium-compatible executable path; overrides the server default."),
        ] = None,
        cookies: Annotated[
            Sequence[SetCookieParam] | None, Field(description="Initial cookies as Playwright cookie dictionaries.")
        ] = None,
        hide_canvas: Annotated[bool, Field(description="Add noise to canvas operations.")] = False,
        block_webrtc: Annotated[bool, Field(description="Disable non-proxied WebRTC UDP to reduce IP leaks.")] = False,
        allow_webgl: Annotated[bool, Field(description="Enable WebGL; disabling it can trigger bot detection.")] = True,
        additional_args: Annotated[
            Optional[Dict], Field(description="Browser context options that override Scrapling settings.")
        ] = None,
    ) -> SessionCreatedModel:
        ...

    async def browser_save_state(
        self,
        session_id: Annotated[str, Field(description="Browser session ID.")],
        path: Annotated[
            NonEmptyString,
            Field(
                description="File on the MCP server host; relative to its working directory. Overwrites the file; parent must exist."
            ),
        ],
    ) -> str:
        ...

    async def browser_load_state(
        self,
        session_id: Annotated[str, Field(description="Browser session ID.")],
        path: Annotated[
            NonEmptyString, Field(description="File on the MCP server host; relative to its working directory.")
        ],
    ) -> str:
        ...

    async def open_request_session(
        self,
        session_id: Annotated[
            Optional[str], Field(description="Custom ID; a random 12-character hex ID if omitted.")
        ] = None,
        impersonate: Annotated[
            _MCPImpersonateType,
            Field(
                description='Browser/version to impersonate; "chrome" uses the latest supported Chrome profile. Lists pick randomly per attempt; None disables impersonation.'
            ),
        ] = "chrome",
        proxy: Annotated[
            Optional[str], Field(description="Proxy URL for all session requests, optionally including credentials.")
        ] = None,
    ) -> SessionCreatedModel:
        ...

    async def close_session(
        self,
        session_id: Annotated[str, Field(description="Session ID to close.")],
    ) -> SessionClosedModel:
        ...

    async def list_sessions(self) -> List[SessionInfo]:
        ...

    async def browser_network_requests(
        self,
        session_id: Annotated[str, Field(description="Browser session ID.")],
        url_pattern: Annotated[Optional[str], Field(description="Filter URLs by regular expression.")] = None,
        include_static: Annotated[bool, Field(description="Include successful non-API requests too.")] = False,
        after_id: Annotated[
            int, Field(ge=0, description="Return requests with a higher ID; use next_cursor for more.")
        ] = 0,
        limit: Annotated[int, Field(ge=1, le=200, description="Maximum requests to return.")] = 50,
    ) -> NetworkRequestsModel:
        ...

    async def browser_network_request(
        self,
        session_id: Annotated[str, Field(description="Browser session ID.")],
        request_id: Annotated[int, Field(ge=1, description="ID from `browser_network_requests`.")],
        part: Annotated[
            NetworkPart, Field(description="Request summary, headers, or text body; incomplete headers are marked.")
        ] = "summary",
    ) -> NetworkRequestModel:
        ...

    async def browser_extract(
        self,
        session_id: Annotated[str, Field(description="Browser session ID")],
        extraction_type: Annotated[
            SessionExtractionType, Field(description="Output format; defaults to an AI ARIA snapshot.")
        ] = "snapshot",
        target: Annotated[
            Optional[NonEmptyString],
            Field(description="Playwright selector or aria-ref=<ref> matching one element; omitted reads the page."),
        ] = None,
        depth: Annotated[
            Optional[int],
            Field(description="Snapshot depth before search; unlimited if omitted. Ignored for other formats."),
        ] = None,
        boxes: Annotated[
            bool, Field(description="Include viewport bounding boxes in snapshots; ignored for other formats.")
        ] = True,
        search: Annotated[
            Optional[NonEmptyString],
            Field(description="Snapshot-only Python regex; case-sensitive unless (?i). No matches returns empty text."),
        ] = None,
        main_content_only: Annotated[
            bool, Field(description="Clean body/target content for AI; ignored for snapshots.")
        ] = True,
    ) -> str:
        ...

    async def _browser_snapshot(
        self,
        session_id: str,
        css_selector: Optional[str] = None,
        depth: Optional[int] = None,
        boxes: bool = True,
    ) -> str:
        ...

    @contextmanager
    def _browser_page(self, session_id: str) -> Iterator[Tuple[Any, Any]]:
        ...

    async def browser_actions(
        self,
        session_id: Annotated[str, Field(description="Browser session ID")],
        actions: Annotated[
            List[BrowserAction],
            Field(
                min_length=1,
                description="Ordered actions; fields need target; move/click need target or viewport (x, y); mouse_down/mouse_up act at the current pointer.",
            ),
        ],
        slowly: Annotated[
            bool,
            Field(
                description="Fresh random delays: 50-150 ms per character, 100-300 ms between all actions, including waits."
            ),
        ] = False,
    ) -> str:
        ...

    async def browser_evaluate(
        self,
        session_id: Annotated[str, Field(description="Browser session ID")],
        expression: Annotated[NonEmptyString, Field(description="JavaScript expression or function to invoke.")],
        arg: Annotated[
            Optional[Dict[str, Any]],
            Field(description="JSON object passed to the function; use properties for scalar or array values."),
        ] = None,
        isolated_context: Annotated[
            bool,
            Field(
                description="False accesses the page's own JS variables; True uses a separate context with the same DOM."
            ),
        ] = True,
    ) -> str:
        ...

    async def browser_screenshot(
        self,
        session_id: Annotated[str, Field(description="Browser session ID")],
        image_type: Annotated[ScreenshotType, Field(description="Image format.")] = "png",
        full_page: Annotated[
            bool, Field(description="Capture the full scrollable page; incompatible with selector/ref.")
        ] = False,
        quality: Annotated[
            Optional[Annotated[int, Field(ge=0, le=100)]], Field(description="JPEG quality, 0-100; invalid for PNG.")
        ] = None,
        timeout: Annotated[
            NonNegativeFiniteFloat, Field(description="Capture limit in milliseconds; 0 disables it.")
        ] = 30000,
        selector: Annotated[
            Optional[NonEmptyString],
            Field(description="Playwright selector matching one element; omit when using ref."),
        ] = None,
        ref: Annotated[
            Optional[NonEmptyString],
            Field(description="Current snapshot element reference; omit both targets for page capture."),
        ] = None,
    ) -> List[ImageContent | TextContent]:
        ...

    async def browser_observe(
        self,
        session_id: Annotated[str, Field(description="Browser session ID")],
        duration_ms: Annotated[int, Field(ge=100, le=5000, description="Observation window in milliseconds.")] = 1500,
        max_frames: Annotated[int, Field(ge=2, le=20, description="Maximum number of sampled frames.")] = 12,
    ) -> List[ImageContent | TextContent]:
        ...

    @staticmethod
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
        timeout: Annotated[Optional[int | float], Field(description="Timeout in seconds.")] = 30,
        follow_redirects: Annotated[
            FollowRedirects,
            Field(
                description='"safe" blocks redirects to private/internal IPs; True allows all; False disables redirects.'
            ),
        ] = "safe",
        max_pages: Annotated[int, Field(description="Maximum number of pages to follow.")] = 1,
        useragent: Annotated[Optional[str], Field(description="User-Agent override.")] = None,
        timezone_id: Annotated[
            str | None,
            Field(description="Browser timezone; uses the system timezone if omitted."),
        ] = None,
        real_chrome: Annotated[bool, Field(description="Use locally installed Chrome.")] = False,
        hide_canvas: Annotated[bool, Field(description="Add noise to canvas operations.")] = False,
        block_ads: Annotated[bool, Field(description="Block ads.")] = True,
        block_webrtc: Annotated[bool, Field(description="Disable non-proxied WebRTC UDP to reduce IP leaks.")] = False,
        allow_webgl: Annotated[bool, Field(description="Enable WebGL; disabling it can trigger bot detection.")] = True,
        network_idle: Annotated[bool, Field(description="Try to wait for 500 ms without network activity; continue if the wait fails.")] = False,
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
        pierce_shadow: Annotated[bool, Field(description="Include open Shadow DOM content.")] = False,
    ) -> ResponseModel:
        ...

    async def serve(
        self,
        http: bool,
        host: str,
        port: int,
        allowed_hosts: Sequence[str] = (),
        allow_unauthenticated: bool = False,
    ):
        ...
