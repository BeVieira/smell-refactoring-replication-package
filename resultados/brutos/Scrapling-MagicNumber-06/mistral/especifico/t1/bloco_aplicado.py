    class Constants:
        DARK_COLOR_SCHEME = "dark"
        DEFAULT_DEVICE_SCALE_FACTOR = 2

        HARMFUL_ARGS = frozenset(["--no-sandbox", "--disable-setuid-sandbox"])

    def __validate_routine__(
        self, params: Dict, model: type[PlaywrightConfig] | type[StealthConfig]
    ) -> PlaywrightConfig | StealthConfig:
        self._context_options: Dict[str, Any] = {
            "color_scheme": Constants.DARK_COLOR_SCHEME,
            "device_scale_factor": Constants.DEFAULT_DEVICE_SCALE_FACTOR
        }
        self._browser_options: Dict[str, Any] = {
            "args": DEFAULT_ARGS,
            "ignore_default_args": Constants.HARMFUL_ARGS,
        }
        if "__max_pages" in params:
            params["max_pages"] = params.pop("__max_pages")

        config = validate(params, model=model)
        self._headers_keys = (
            {header.lower() for header in config.extra_headers.keys()} if config.extra_headers else set()
        )

        return config
