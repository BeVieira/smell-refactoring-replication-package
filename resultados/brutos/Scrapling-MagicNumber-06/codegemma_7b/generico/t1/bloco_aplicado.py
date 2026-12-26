    from typing import Dict, Any

    class ConfigValidator:
        def __validate_routine__(
            self, params: Dict, model: type[PlaywrightConfig] | type[StealthConfig]
        ) -> PlaywrightConfig | StealthConfig:
            # Dark color scheme bypasses the 'prefersLightColor' check in creepjs
            context_options: Dict[str, Any] = {"color_scheme": "dark", "device_scale_factor": 2}
            browser_options: Dict[str, Any] = {
                "args": DEFAULT_ARGS,
                "ignore_default_args": HARMFUL_ARGS,
            }

            if "__max_pages" in params:
                params["max_pages"] = params.pop("__max_pages")

            config = validate(params, model=model)
            headers_keys = (
                {header.lower() for header in config.extra_headers.keys()} if config.extra_headers else set()
            )

            return config
