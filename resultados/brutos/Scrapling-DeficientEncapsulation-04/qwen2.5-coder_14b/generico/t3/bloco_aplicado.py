from typing import Any, Dict, Tuple, Optional, overload, Type

class BaseSessionMixin:
    _config: "PlaywrightConfig | StealthConfig"

    @overload
    def __validate_routine__(self, params: Dict, model: Type[StealthConfig]) -> StealthConfig: ...

    @overload
    def __validate_routine__(self, params: Dict, model: Type[PlaywrightConfig]) -> PlaywrightConfig: ...

    def __validate_routine__(
        self, params: Dict, model: Type[PlaywrightConfig] | Type[StealthConfig]
    ) -> PlaywrightConfig | StealthConfig:
        self._context_options = {"color_scheme": "dark", "device_scale_factor": 2}
        self._browser_options = {
            "args": DEFAULT_ARGS,
            "ignore_default_args": HARMFUL_ARGS,
        }
        if "__max_pages" in params:
            params["max_pages"] = params.pop("__max_pages")

        config = validate(params, model=model)
        self._headers_keys = {header.lower() for header in config.extra_headers} if config.extra_headers else set()

        return config

    def __generate_context_options__(self) -> None:
        config = self._config
        self._context_options.update(
            {
                "proxy": config.proxy,
                "timezone_id": config.timezone_id,
                "extra_http_headers": config.extra_headers,
            }
        )
        if config.useragent:
            self._context_options["user_agent"] = config.useragent
        elif not config.useragent and config.headless:
            self._context_options["user_agent"] = self._get_default_useragent(config.real_chrome)

        if config.additional_args:
            self._context_options.update(config.additional_args)

    def _get_default_useragent(self, real_chrome: bool) -> str:
        return self._get_default_chrome_useragent() if real_chrome else self._get_default_useragent()

    def _get_default_chrome_useragent(self) -> str:
        return __default_chrome_useragent__

    def _get_default_useragent(self) -> str:
        return __default_useragent__

    def __generate_options__(self, extra_flags: Tuple | None = None) -> None:
        self.__generate_context_options__()
        config = self._config
        flags = self._browser_options["args"]
        if config.extra_flags or extra_flags:
            flags = list(set(flags + list(extra_flags or ()) + list(config.extra_flags or ())))
        if config.dns_over_https:
            flags.append("--dns-over-https-templates=https://cloudflare-dns.com/dns-query")
        if config.locale:
            base_lang = config.locale.split("-")[0].lower()
            accept_lang = f"{config.locale},{base_lang}" if base_lang != config.locale.lower() else config.locale
            flags.extend([f"--lang={config.locale}", f"--accept-lang={accept_lang}"])
        self._browser_options.update(
            {"args": flags, "headless": config.headless, "channel": "chrome" if config.real_chrome else "chromium"}
        )
        if config.executable_path:
            self._browser_options["executable_path"] = config.executable_path
        self._user_data_dir = config.user_data_dir

    def _build_context_with_proxy(self, proxy: Optional[ProxyType] = None) -> Dict[str, Any]:
        context_options = self._context_options.copy()

        if proxy:
            context_options["proxy"] = construct_proxy_dict(proxy)

        return context_options
