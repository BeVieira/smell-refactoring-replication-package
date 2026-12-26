    from typing import Any, Dict, Optional, Union
    from urllib.parse import urlparse
    from dataclasses import asdict, field
    from copy import deepcopy
    from functools import reduce
    from collections import defaultdict
    from dataclasses_json import dataclass, json_dataclass
    from pydantic import BaseModel, Field, Annotated, validator
    from aiohttp import ClientSession, ClientResponse, Headers, Request
    from aiohttp.cookies import RFC6265Dict
    from aiohttp.exceptions import ClientError
    from aiohttp_requests import FetcherSession
    from aiohttp_requests.exceptions import FetcherError

    SUPPORTED_HTTP_METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE", "HEAD")
    extraction_types = ("markdown", "html", "plaintext", "json", "xml")
    FollowRedirects = str

    @dataclass
    class _Credentials:
        username: Optional[str]
        password: Optional[str]

    @dataclass
    class _RequestOptions:
        headers: Headers
        cookies: RFC6265Dict
        timeout: Optional[int | float] = 30
        retries: Optional[int] = 3
        retry_delay: Optional[int] = 1
        follow_redirects: FollowRedirects = "safe"
        max_redirects: int = 30
        impersonate: str = "chrome"
        stealthy_headers: bool = True

    @dataclass
    class _ProxyCredentials:
        username: Optional[str]
        password: Optional[str]

    @dataclass
    class _AuthCredentials:
        username: Optional[str]
        password: Optional[str]

    @dataclass
    class _RequestParams:
        params: Optional[Dict[str, Any]] = None
        data: Optional[Union[Dict[str, str], str]] = None
        json: Optional[Union[Dict[str, Any], List[Any]]] = None

    @dataclass
    class _URL:
        url: str
        method: str = "GET"
        _options: _RequestOptions
        _params: _RequestParams
        _auth: Optional[_AuthCredentials] = None
        _proxy: Optional[str] = None
        _proxy_auth: Optional[_ProxyCredentials] = None
        _headers: Headers = field(default_factory=Headers)

        @validator("url")
        def validate_url(cls, v):
            parsed = urlparse(v)
            if not all((parsed.scheme, parsed.netloc)):
                raise ValueError("Invalid URL")
            return v

        @validator("method")
        def validate_method(cls, v):
            if v not in SUPPORTED_HTTP_METHODS:
                raise ValueError("Invalid HTTP method")
            return v

        @validator("_options")
        def validate_options(cls, v):
            if not all(k in asdict(cls) for k in v.__dict__):
                raise ValueError("Invalid request options")
            return v

        @validator("_params")
        def validate_params(cls, v):
            if not all(k in asdict(cls) for k in v.__dict__):
                raise ValueError("Invalid request parameters")
            return v

        @validator("_auth")
        def validate_auth(cls, v):
            if v is not None:
                if not all(k in asdict(cls) for k in v.__dict__):
                    raise ValueError("Invalid authentication credentials")
            return v

        @validator("_proxy")
        def validate_proxy(cls, v):
            if v is not None:
                parsed = urlparse(v)
                if not all((parsed.scheme, parsed.netloc)):
                    raise ValueError("Invalid proxy URL")
            return v

        @validator("_proxy_auth")
        def validate_proxy_auth(cls, v):
            if v is not None:
                if not all(k in asdict(cls) for k in v.__dict__):
                    raise ValueError("Invalid proxy authentication credentials")
            return v

        @validator("_headers")
        def validate_headers(cls, v):
            if v is not None:
                if not all(k in asdict(cls) for k in v.__dict__):
                    raise ValueError("Invalid headers")
            return v

        def __post_init__(self):
            self._options._headers.update(self._headers)
            self._params_dict = deepcopy(self._params.params or {})
            self._params_dict.update({k: v for k, v in self._params.data.items() if k})
            self._params_dict.update({k: json.dumps(v) for k, v in self._params.json.items() if k})

        def _get_request_kwargs(self) -> Dict[str, Any]:
            request_kwargs = {
                "auth": self._auth,
                "proxy": self._proxy,
                "http3": self._options.stealthy_headers,
                "verify": self._options.verify,
            }
            if self._proxy_auth:
                request_kwargs["proxy_auth"] = self._proxy_auth
            if self._options.follow_redirects != "safe":
                request_kwargs["follow_redirects"] = self._options.follow_redirects
            if self._options.max_redirects != 30:
                request_kwargs["max_redirects"] = self._options.max_redirects
            if self._options.retries != 3:
                request_kwargs["retries"] = self._options.retries
            if self._options.retry_delay != 1:
                request_kwargs["retry_delay"] = self._options.retry_delay
            if self._options.timeout != 30:
                request_kwargs["timeout"] = self._options.timeout
            if self._options.impersonate != "chrome":
                request_kwargs["impersonate"] = self._options.impersonate
            return request_kwargs

        async def _make_request(self) -> ClientResponse:
            async with FetcherSession() as session:
                request = Request(
                    method=self.method,
                    url=self.url,
                    headers=self._options._headers,
                    cookies=self._options.cookies,
                    params=self._params_dict,
                    data=self._params.data if self.method != "GET" else None,
                    json=self._params.json if self.method != "GET" else None,
                    **self._get_request_kwargs(),
                )
                try:
                    response = await session.send(request)
                except (ClientError, FetcherError) as e:
                    raise e
                return response

        @staticmethod
        def _normalize_credentials(credentials: Optional[_AuthCredentials] or Optional[_ProxyCredentials]) -> Optional[Dict[str, Any]]:
            if credentials is None:
                return None
            normalized = {"username": credentials.username, "password": credentials.password}
            return normalized

    @dataclass
    class ResponseModel(BaseModel):
        content: str
        status_code: int
        headers: Dict[str, str]

        class Config:
            arbitrary_types_allowed = True

    async def make_request(url: str) -> ResponseModel:
        request = _URL(url)
        response = await request._make_request()
        return _translate_response(response, request.extraction_type, request.css_selector, request.options.main_content_only)

    def _translate_response(
        response: ClientResponse,
        extraction_type: str,
        css_selector: Optional[str] = None,
        main_content_only: bool = True,
    ) -> ResponseModel:
        content = response.content.decode()
        headers = dict(response.headers)
        status_code = response.status

        if main_content_only:
            soup = BeautifulSoup(content, "html.parser")
            content = soup.body.get_text()

        if extraction_type == "json":
            content = json.loads(content)
        elif extraction_type == "xml":
            content = etree.fromstring(content)

        if css_selector:
            content = [e.get_text(strip=True) for e in BeautifulSoup(content, "html.parser").select(css_selector)]

        return ResponseModel(content=content, status_code=status_code, headers=headers)
