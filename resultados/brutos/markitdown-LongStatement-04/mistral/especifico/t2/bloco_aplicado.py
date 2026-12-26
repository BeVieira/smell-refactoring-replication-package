    def enable_builtins(self, **kwargs):
        if not self._builtins_enabled:
            self._builtins_enabled = True
            self._llm_client, self._llm_model, self._llm_prompt, self._exiftool_path, self._style_map = (
                kwargs.get(key) for key in ["llm_client", "llm_model", "llm_prompt", "exiftool_path", "style_map"]
            )
            if not self._exiftool_path:
                self._exiftool_path = os.getenv("EXIFTOOL_PATH")
                if not self._exiftool_path:
                    candidate = shutil.which("exiftool")
                    if candidate:
                        self._exiftool_path = os.path.abspath(candidate)
                        candidate_dir = os.path.normcase(os.path.dirname(self._exiftool_path))
                        candidate_dirs = [
                            normcase_dir
                            for normcase_dir in [
                                "/usr/bin",
                                "/usr/local/bin",
                                "/opt",
                                "/opt/bin",
                                "/opt/local/bin",
                                "/opt/homebrew/bin",
                                "C:\\Windows\\System32",
                                "C:\\Program Files",
                                "C:\\Program Files (x86)",
                            ]
                            if os.path.normcase(normcase_dir) == candidate_dir
                        ]
                        if candidate_dir in candidate_dirs:
                            pass

            self.register_converters()

            docintel_endpoint = kwargs.get("docintel_endpoint")
            if docintel_endpoint is not None:
                self.register_converter(
                    self._create_docintel_converter(**kwargs),
                )

            cu_endpoint = kwargs.get("cu_endpoint")
            if cu_endpoint is not None:
                self.register_converter(
                    self._create_cu_converter(**kwargs),
                )

        else:
            warn("Built-in converters are already enabled.", RuntimeWarning)

        def _create_docintel_converter(self, **kwargs):
            docintel_args: Dict[str, Any] = {}
            docintel_args["endpoint"] = kwargs["docintel_endpoint"]

            docintel_credential = kwargs.get("docintel_credential")
            if docintel_credential is not None:
                docintel_args["credential"] = docintel_credential

            docintel_types = kwargs.get("docintel_file_types")
            if docintel_types is not None:
                docintel_args["file_types"] = docintel_types

            docintel_version = kwargs.get("docintel_api_version")
            if docintel_version is not None:
                docintel_args["api_version"] = docintel_version

            docintel_model_id = kwargs.get("docintel_model_id")
            if docintel_model_id is not None:
                docintel_args["model_id"] = docintel_model_id

            docintel_features = kwargs.get("docintel_features")
            if docintel_features is not None:
                docintel_args["features"] = docintel_features

            docintel_query_fields = kwargs.get("docintel_query_fields")
            if docintel_query_fields is not None:
                docintel_args["query_fields"] = docintel_query_fields

            return DocumentIntelligenceConverter(**docintel_args)

        def _create_cu_converter(self, **kwargs):
            cu_args: Dict[str, Any] = {}
            cu_args["endpoint"] = kwargs["cu_endpoint"]

            cu_credential = kwargs.get("cu_credential")
            if cu_credential is not None:
                cu_args["credential"] = cu_credential

            cu_analyzer_id = kwargs.get("cu_analyzer_id")
            if cu_analyzer_id is not None:
                cu_args["analyzer_id"] = cu_analyzer_id

            cu_file_types = kwargs.get("cu_file_types")
            if cu_file_types is not None:
                cu_args["file_types"] = cu_file_types

            return ContentUnderstandingConverter(**cu_args)

        def register_converters(self):
            self._register_converters(
                [
                    PlainTextConverter(),
                    ZipConverter(markitdown=self),
                    HtmlConverter(),
                    RssConverter(),
                    WikipediaConverter(),
                    YouTubeConverter(),
                    BingSerpConverter(),
                    DocxConverter(),
                    XlsxConverter(),
                    XlsConverter(),
                    PptxConverter(),
                    AudioConverter(),
                    ImageConverter(),
                    IpynbConverter(),
                    PdfConverter(),
                    OutlookMsgConverter(),
                    EpubConverter(),
                    CsvConverter(),
                ],
                PRIORITY_GENERIC_FILE_FORMAT,
            )
