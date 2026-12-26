    from pathlib import Path
    import os
    import shutil
    from typing import Dict

    class ConverterRegistry:
        def __init__(self):
            self._converters = []
            self._builtins_enabled = True

        def register_converter(self, converter, priority=PRIORITY_GENERIC_FILE_FORMAT):
            self._converters.insert(0, (priority, converter))

        def get_converters(self):
            return sorted(self._converters, key=lambda x: x[0])

    class BuiltinConfig:
        def __init__(
            self,
            llm_client=None,
            llm_model=None,
            llm_prompt=None,
            exiftool_path=None,
            style_map=None,
            docintel_endpoint=None,
            docintel_credential=None,
            docintel_file_types=None,
            docintel_api_version=None,
            docintel_model_id=None,
            docintel_features=None,
            docintel_query_fields=None,
            cu_endpoint=None,
            cu_credential=None,
            cu_analyzer_id=None,
            cu_file_types=None,
        ):
            self.llm_client = llm_client
            self.llm_model = llm_model
            self.llm_prompt = llm_prompt
            self.exiftool_path = self._get_exiftool_path(exiftool_path)
            self.style_map = style_map
            self.docintel_endpoint = docintel_endpoint
            self.docintel_credential = docintel_credential
            self.docintel_file_types = docintel_file_types
            self.docintel_api_version = docintel_api_version
            self.docintel_model_id = docintel_model_id
            self.docintel_features = docintel_features
            self.docintel_query_fields = docintel_query_fields
            self.cu_endpoint = cu_endpoint
            self.cu_credential = cu_credential
            self.cu_analyzer_id = cu_analyzer_id
            self.cu_file_types = cu_file_types

        @staticmethod
        def _get_exiftool_path(exiftool_path):
            if exiftool_path is None:
                exiftool_path = os.getenv("EXIFTOOL_PATH")

                if exiftool_path is None:
                    candidate = shutil.which("exiftool")
                    if candidate:
                        candidate = Path(candidate).absolute()
                        candidate_dir = candidate.parent
                        for well_known_path in [
                            Path("/usr/bin"),
                            Path("/usr/local/bin"),
                            Path("/opt"),
                            Path("/opt/bin"),
                            Path("/opt/local/bin"),
                            Path("/opt/homebrew/bin"),
                            Path("C:\\Windows\\System32"),
                            Path("C:\\Program Files"),
                            Path("C:\\Program Files (x86)"),
                        ]:
                            if candidate_dir in well_known_path:
                                exiftool_path = str(candidate)
                                break

            return exiftool_path

    def enable_builtins(registry: ConverterRegistry, **kwargs) -> None:
        config = BuiltinConfig(**kwargs)
        registry._converters = registry.get_converters() + config.get_converters().get_converters()
        registry._builtins_enabled = True
