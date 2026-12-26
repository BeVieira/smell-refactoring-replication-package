    def enable_builtins(self, **kwargs) -> None:
        """
        Enable and register built-in converters.
        Built-in converters are enabled by default.
        This method should only be called once, if built-ins were initially disabled.
        """
        if not self._builtins_enabled:
            self._initialize_builtins(kwargs)
            self._register_converters()
            self._builtins_enabled = True
        else:
            warn("Built-in converters are already enabled.", RuntimeWarning)

    def _initialize_builtins(self, kwargs: Dict[str, Any]) -> None:
        self._llm_client = kwargs.get("llm_client")
        self._llm_model = kwargs.get("llm_model")
        self._llm_prompt = kwargs.get("llm_prompt")
        self._exiftool_path = kwargs.get("exiftool_path")
        self._style_map = kwargs.get("style_map")

        if self._exiftool_path is None:
            self._exiftool_path = os.getenv("EXIFTOOL_PATH")

        if self._exiftool_path is None:
            self._exiftool_path = self._find_exiftool_path()

    def _register_converters(self) -> None:
        self._register_generic_converters()
        self._register_specific_converters()
        self._register_document_intelligence_converter()
        self._register_content_understanding_converter()

    def _register_generic_converters(self) -> None:
        self.register_converter(
            PlainTextConverter(), priority=PRIORITY_GENERIC_FILE_FORMAT
        )
        self.register_converter(
            ZipConverter(markitdown=self), priority=PRIORITY_GENERIC_FILE_FORMAT
        )
        self.register_converter(
            HtmlConverter(), priority=PRIORITY_GENERIC_FILE_FORMAT
        )

    def _register_specific_converters(self) -> None:
        self.register_converter(RssConverter())
        self.register_converter(WikipediaConverter())
        self.register_converter(YouTubeConverter())
        self.register_converter(BingSerpConverter())
        self.register_converter(DocxConverter())
        self.register_converter(XlsxConverter())
        self.register_converter(XlsConverter())
        self.register_converter(PptxConverter())
        self.register_converter(AudioConverter())
        self.register_converter(ImageConverter())
        self.register_converter(IpynbConverter())
        self.register_converter(PdfConverter())
        self.register_converter(OutlookMsgConverter())
        self.register_converter(EpubConverter())
        self.register_converter(CsvConverter())

    def _register_document_intelligence_converter(self) -> None:
        if self._docintel_endpoint:
            docintel_args = self._build_docintel_args()
            self.register_converter(
                DocumentIntelligenceConverter(**docintel_args),
            )

    def _register_content_understanding_converter(self) -> None:
        if self._cu_endpoint:
            cu_args = self._build_cu_args()
            self.register_converter(
                ContentUnderstandingConverter(**cu_args),
            )

    def _build_docintel_args(self) -> Dict[str, Any]:
        docintel_args: Dict[str, Any] = {"endpoint": self._docintel_endpoint}
        self._add_if_present(docintel_args, "docintel_credential")
        self._add_if_present(docintel_args, "docintel_file_types")
        self._add_if_present(docintel_args, "docintel_api_version")
        self._add_if_present(docintel_args, "docintel_model_id")
        self._add_if_present(docintel_args, "docintel_features")
        self._add_if_present(docintel_args, "docintel_query_fields")
        return docintel_args

    def _build_cu_args(self) -> Dict[str, Any]:
        cu_args: Dict[str, Any] = {"endpoint": self._cu_endpoint}
        self._add_if_present(cu_args, "cu_credential")
        self._add_if_present(cu_args, "cu_analyzer_id")
        self._add_if_present(cu_args, "cu_file_types")
        return cu_args

    def _add_if_present(self, args: Dict[str, Any], key: str) -> None:
        if key in self._kwargs:
            args[key] = self._kwargs[key]
