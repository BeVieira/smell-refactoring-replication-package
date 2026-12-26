    DARK_COLOR_SCHEME = "dark"
    DOUBLE_DEVICE_SCALE_FACTOR = 2
    DEFAULT_ARGS = ...
    HARMFUL_ARGS = ...

    MAX_PAGES_KEY = "__max_pages"

    def __validate_routine__(
        self, params: Dict, model: type[PlaywrightConfig] | type[StealthConfig]
    ) -> PlaywrightConfig | StealthConfig:
        self._context_options = {
            "color_scheme": DARK_COLOR_SCHEME,
            "device_scale_factor": DOUBLE_DEVICE_SCALE_FACTOR,
        }
        self._browser_options = {
            "args": DEFAULT_ARGS,
            "ignore_default_args": HARMFUL_ARGS,
        }
        if MAX_PAGES_KEY in params:
            params[MAX_PAGES_KEY] = params.pop(MAX_PAGES_KEY)

        config = validate(params, model=model)
        self._headers_keys = (
            {header.lower() for header in config.extra_headers.keys()} if config.extra_headers else set()
        )

        return config
