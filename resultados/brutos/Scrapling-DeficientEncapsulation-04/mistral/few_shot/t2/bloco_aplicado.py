from typing import Dict, Any, Type, Union, Tuple
from collections.abc import Iterable

class BaseSessionMixin:
    _config: Union[Type["PlaywrightConfig"], Type["StealthConfig"]]

    def __validate_routine__(
        self, params: Dict, model: Type[Union["PlaywrightConfig", "StealthConfig"]]
    ) -> Union["PlaywrightConfig", "StealthConfig"]:
        self._context_options = {"color_scheme": "dark", "device_scale_factor": 2}
        self._browser_options = {
            "args": DEFAULT_ARGS,
            "ignore_default_args": HARMFUL_ARGS,
        }

        if "__max_pages" in params:
            params["max_pages"] = params.pop("__max_pages")

        config = validate(params, model=model)
        self._headers_keys = (
            {header.lower() for header in config.extra_headers.keys()}
            if config.extra_headers
            else set()
        )

        return config

    def __generate_context_options__(self) -> None:
        config = self._config
        options = {
            "proxy": config.proxy,
            "timezone_id": config.timezone_id,
            "extra_http_headers": config.extra_headers,
        }

        if config.useragent:
            options["user_agent"] = config.useragent
        elif not config.useragent and config.headless:
            options["user_agent"] = (
                __default_chrome_useragent__ if config.real_chrome else __default_useragent__
            )

        if config.additional_args:
            options.update(config.additional_args)

        self._context_options = options

    def __generate_options__(self, extra_flags: Iterable[str] = None) -> None:
        self.__generate_context_options__()
        flags = self._browser_options["args"]
        if self._config.extra_flags or extra_flags:
            flags = list(set(tuple(flags) + tuple(self._config.extra_flags or ()) + tuple(extra_flags or ())))
        if self._config.dns_over_https:
            flags = list(flags) + ["--dns-over-https-templates=https://cloudflare-dns.com/dns-query"]
        if self._config.locale:
            base_lang = self._config.locale.split("-")[0].lower()
            accept_lang = f"{self._config.locale},{base_lang}" if base_lang != self._config.locale.lower() else self._config.locale
            flags = list(flags) + [f"--lang={self._config.locale}", f"--accept-lang={accept_lang}"]
        self._browser_options.update(
            {
                "args": flags,
                "headless": self._config.headless,
                "channel": "chrome" if self._config.real_chrome else "chromium",
            }
        )
        if self._config.executable_path:
            self._browser_options["executable_path"] = self._config.executable_path
        self._user_data_dir = self._config.user_data_dir

    def _build_context_with_proxy(self, proxy: Optional[ProxyType] = None) -> Dict[str, Any]:
        context_options = self._context_options.copy()

        # Override proxy if provided
        if proxy:
            context_options["proxy"] = construct_proxy_dict(proxy)

        return context_options
