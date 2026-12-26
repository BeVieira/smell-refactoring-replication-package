class BaseSessionMixin:
    _config: "PlaywrightConfig | StealthConfig"

    def __validate_routine__(self, params: Dict) -> PlaywrightConfig | StealthConfig:
        self._context_options = {"color_scheme": "dark", "device_scale_factor": 2}
        self._browser_options = {
            "args": DEFAULT_ARGS,
            "ignore_default_args": HARMFUL_ARGS,
        }

        if "__max_pages" in params:
            params["max_pages"] = params.pop("__max_pages")

        config = validate(params, model=self._config.__class__)
        self._headers_keys = (
            {header.lower() for header in config.extra_headers.keys()} if config.extra_headers else set()
        )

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
        else:
            self._context_options["user_agent"] = (
                getattr(config, "__default_chrome_useragent__", None)
                if config.real_chrome
                else getattr(config, "__default_useragent__", None)
            )

        self._context_options.update(config.additional_args or {})

    def __generate_options__(self, extra_flags: Tuple | None = None) -> None:
        self.__generate_context_options__()
        config = self._config
        flags = self._browser_options["args"]

        if config.extra_flags or extra_flags:
            flags = list(set(tuple(flags) + tuple(extra_flags or ()) + tuple(config.extra_flags or ())))

        if config.dns_over_https:
            flags.append("--dns-over-https-templates=https://cloudflare-dns.com/dns-query")

        if config.locale:
            base_lang = config.locale.split("-")[0].lower()
            accept_lang = f"{config.locale},{base_lang}" if base_lang != config.locale.lower() else config.locale
            flags.extend([f"--lang={config.locale}", f"--accept-lang={accept_lang}"])

        self._browser_options.update(
            {
                "args": flags,
                "headless": config.headless,
                "channel": "chrome" if config.real_chrome else "chromium",
            }
        )

        if config.executable_path:
            self._browser_options["executable_path"] = config.executable_path

        self._user_data_dir = config.user_data_dir

    def _build_context_with_proxy(self, proxy: Optional[ProxyType] = None) -> Dict[str, Any]:
        context_options = self._context_options.copy()

        if proxy:
            context_options["proxy"] = construct_proxy_dict(proxy)

        return context_options
