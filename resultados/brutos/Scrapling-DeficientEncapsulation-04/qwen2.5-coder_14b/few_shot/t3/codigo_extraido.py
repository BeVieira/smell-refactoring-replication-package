class BaseSessionMixin:
    _config: "PlaywrightConfig | StealthConfig"

    @overload
    def __validate_routine__(self, params: Dict, model: type[StealthConfig]) -> StealthConfig: ...

    @overload
    def __validate_routine__(self, params: Dict, model: type[PlaywrightConfig]) -> PlaywrightConfig: ...

    def __validate_routine__(
        self, params: Dict, model: type[PlaywrightConfig] | type[StealthConfig]
    ) -> PlaywrightConfig | StealthConfig:
        # Dark color scheme bypasses the 'prefersLightColor' check in creepjs
        self._context_options: Dict[str, Any] = {"color_scheme": "dark", "device_scale_factor": 2}
        self._browser_options: Dict[str, Any] = {
            "args": DEFAULT_ARGS,
            "ignore_default_args": HARMFUL_ARGS,
        }
        if "__max_pages" in params:
            params["max_pages"] = params.pop("__max_pages")

        config = validate(params, model=model)
        self._headers_keys = (
            {header.lower() for header in config.extra_headers.keys()} if config.extra_headers else set()
        )

        return config

    def __generate_context_options__(self) -> None:
        config: PlaywrightConfig | StealthConfig = self._config
        self._context_options.update(
            {
                "proxy": config.proxy,
                "timezone_id": config.timezone_id,
                "extra_http_headers": config.extra_headers,
            }
        )
        # The default useragent in the headful is always correct now in the current versions of Playwright
        if config.useragent:
            self._context_options["user_agent"] = config.useragent
        elif not config.useragent and config.headless:
            self._context_options["user_agent"] = (
                self._get_default_chrome_useragent() if config.real_chrome else self._get_default_useragent()
            )

        if config.additional_args:
            self._context_options.update(config.additional_args)

    def __generate_options__(self, extra_flags: Tuple | None = None) -> None:
        self.__generate_context_options__()
        config = self._config
        flags = self._browser_options["args"]
        if config.extra_flags or extra_flags:
            flags = list(set(tuple(flags) + tuple(extra_flags or ()) + tuple(config.extra_flags or ())))
        if config.dns_over_https:
            flags = list(flags) + ["--dns-over-https-templates=https://cloudflare-dns.com/dns-query"]
        if config.locale:
            base_lang = config.locale.split("-")[0].lower()
            accept_lang = f"{config.locale},{base_lang}" if base_lang != config.locale.lower() else config.locale
            flags = list(flags) + [f"--lang={config.locale}", f"--accept-lang={accept_lang}"]
        self._browser_options.update(
            {"args": flags, "headless": config.headless, "channel": "chrome" if config.real_chrome else "chromium"}
        )
        if config.executable_path:
            self._browser_options["executable_path"] = config.executable_path
        self._user_data_dir = config.user_data_dir

    def _build_context_with_proxy(self, proxy: Optional[ProxyType] = None) -> Dict[str, Any]:
        """
        Build context options with a specific proxy for rotation mode.

        :param proxy: Proxy URL string or Playwright-style proxy dict to use for this context.
        :return: Dictionary of context options for browser.new_context().
        """

        context_options = self._context_options.copy()

        # Override proxy if provided
        if proxy:
            context_options["proxy"] = construct_proxy_dict(proxy)

        return context_options

    def _get_default_chrome_useragent(self) -> str:
        return self._get_default_useragent("chrome")

    def _get_default_useragent(self) -> str:
        return self._get_default_useragent("default")

    def _get_default_useragent(self, useragent_type: str) -> str:
        if useragent_type == "chrome":
            return self.__default_chrome_useragent
        elif useragent_type == "default":
            return self.__default_useragent
        else:
            raise ValueError("Invalid useragent type")

    @property
    def __default_chrome_useragent(self) -> str:
        # This should be defined somewhere in the class or passed as a parameter
        return "Chrome/91.0.4472.124"

    @property
    def __default_useragent(self) -> str:
        # This should be defined somewhere in the class or passed as a parameter
        return "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
