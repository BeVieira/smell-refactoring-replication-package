    from typing import Any, Dict, List, Optional, Union
    from dataclasses import asdict, field
    from pydantic import Annotated, Field, validator
    from playwright.async_api import (
        AsyncSession,
        Page,
        SetCookieParam,
        SelectorWaitStates,
        ResponseModel,
    )

    class BrowserFetchOnceParams(BaseModel):
        url: str
        extraction_type: extraction_types = "markdown"
        css_selector: Optional[str] = None
        main_content_only: bool = True
        headless: bool = True
        google_search: bool = True
        real_chrome: bool = False
        wait: Union[int, float] = 0
        proxy: Optional[Union[str, Dict[str, str]]] = None
        timezone_id: Optional[str] = None
        locale: Optional[str] = None
        extra_headers: Optional[Dict[str, str]] = None
        useragent: Optional[str] = None
        hide_canvas: bool = False
        executable_path: Optional[str] = None
        timeout: Union[int, float] = 30000
        disable_resources: bool = False
        wait_selector: Optional[str] = None
        cookies: Optional[List[SetCookieParam]] = None
        network_idle: bool = False
        wait_selector_state: SelectorWaitStates = "attached"
        block_webrtc: bool = False
        allow_webgl: bool = True
        solve_cloudflare: bool = False
        additional_args: Optional[Dict[str, Any]] = None
        pierce_shadow: bool = False

        @validator("url")
        def url_validation(cls, value: str) -> str:
            if not value.startswith("http"):
                raise ValueError("URL must start with 'http'")
            return value

        @validator("proxy")
        def proxy_validation(cls, value: Optional[Union[str, Dict[str, str]]]) -> Optional[Union[str, Dict[str, str]]]:
            if value and not isinstance(value, dict) and not value.startswith("http"):
                raise ValueError("Proxy must be a URL or a dictionary")
            return value

        @validator("timezone_id", "locale")
        def timezone_locale_validation(cls, value: Optional[str]) -> Optional[str]:
            if value and not value.strip():
                raise ValueError("Timezone/Locale must not be empty")
            return value

        @validator("extra_headers", "useragent", "additional_args")
        def dict_validation(cls, value: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
            if value and not all(isinstance(k, str) for k in value.keys()):
                raise ValueError("Dictionary keys must be strings")
            return value

    async def browser_fetch_once(
        params: BrowserFetchOnceParams
    ) -> ResponseModel:
        async with AsyncSession(**asdict(params)) as session:
            page = await session.new_page()
            await page.goto(params.url, **params.additional_args)

            return _translate_response(page, params.extraction_type, params.css_selector, params.main_content_only)
