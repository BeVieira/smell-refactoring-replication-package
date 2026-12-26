    def __validate_routine__(
        self, params: Dict, model: type[PlaywrightConfig] | type[StealthConfig]
    ) -> PlaywrightConfig | StealthConfig:
        DEVICE_SCALE_FACTOR = self._get_device_scale_factor()
        self._context_options: Dict[str, Any] = {"color_scheme": "dark", "device_scale_factor": DEVICE_SCALE_FACTOR}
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

    def _get_device_scale_factor(self) -> int:
        return self._DEFAULT_DEVICE_SCALE_FACTOR

    _DEFAULT_DEVICE_SCALE_FACTOR = 2
