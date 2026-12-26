from typing import Any, Dict, List, Optional, Sequence, Union
from dataclasses import field
from pydantic import Annotated, Field
from scrapling.utils import _STEALTH_FETCH_KEYS, _translate_response, _normalize_credentials
from scrapling.browser import MCPServer

class ResponseModel:
    def __init__(self, status: int, content: List[Any], url: Optional[str] = None):
        self.status = status
        self.content = content
        self.url = url

class StealthyFetchOptions:
    wait: Union[bool, int] = False
    timeout: Union[int, float] = 30
    google_search: bool = False
    network_idle: bool = False
    pierce_shadow: bool = False
    load_dom: bool = False
    disable_resources: bool = False
    wait_selector: Optional[str] = None
    wait_selector_state: SelectorWaitStates = "attached"
    extra_headers: Optional[Dict[str, str]] = None
    blocked_domains: Optional[Set[str]] = None
    solve_cloudflare: bool = False

class FetchOptions:
    method: str = "GET"
    extraction_type: str = "markdown"
    css_selector: Optional[str] = None
    main_content_only: bool = True
    params: Optional[Dict] = None
    data: Optional[Union[Dict[str, str], str]] = None
    json: Optional[Union[Dict, List]] = None
    headers: Optional[Dict[str, Optional[str]]] = None
    cookies: Optional[Dict[str, str]] = None
    timeout: Union[int, float] = 30
    follow_redirects: FollowRedirects = "safe"
    max_redirects: int = 30
    retries: Optional[int] = 3
    retry_delay: Optional[int] = 1
    auth: Optional[Dict[str, str]] = None
    verify: bool = True
    http3: bool = False
    stealthy_headers: bool = True

    def __getitem__(self, item):
        return getattr(self, item)

class StealthyBrowser:
    async def browser_fetch(
        self,
        url: str,
        session_id: str,
        **options: FetchOptions
    ) -> ResponseModel:
        ...

    async def session_make_request(
        self,
        url: str,
        session_id: str,
        **options: FetchOptions
    ) -> ResponseModel:
        ...

    @staticmethod
    def _transport_security(allowed_hosts: Sequence[str]) -> Optional[TransportSecuritySettings]:
        ...

    def _build_server(self, host: str, port: int) -> MCPServer:
        ...

    def serve(
        self,
        http: bool,
        host: str,
        port: int,
        allowed_hosts: Sequence[str] = (),
        allow_unauthenticated: bool = False,
    ):
        ...
