    from typing import Dict, Type
    import setops

    class ConfigValidator:
        def __init__(self):
            self._context_options = {"color_scheme": "dark", "device_scale_factor": 2}
            self._browser_options = {
                "args": DEFAULT_ARGS,
                "ignore_default_args": HARMFUL_ARGS
            }

        def _process_params(self, params: Dict) -> Dict:
            if "__max_pages" in params:
                params["max_pages"] = params.pop("__max_pages")
            return params

        def validate(self, params: Dict, model: Type[...]) -> model:
            params = self._process_params(params)
            config = validate(params, model=model)
            self._headers_keys = setops.Set(config.extra_headers.keys()) if config.extra_headers else set()
            return config
