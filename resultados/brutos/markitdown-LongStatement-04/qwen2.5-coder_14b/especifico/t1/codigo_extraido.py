    def enable_builtins(self, **kwargs) -> None:
        """
        Enable and register built-in converters.
        Built-in converters are enabled by default.
        This method should only be called once, if built-ins were initially disabled.
        """
        if not self._builtins_enabled:
            # TODO: Move these into converter constructors
            self._llm_client = kwargs.get("llm_client")
            self._llm_model = kwargs.get("llm_model")
            self._llm_prompt = kwargs.get("llm_prompt")
            self._exiftool_path = kwargs.get("exiftool_path")
            self._style_map = kwargs.get("style_map")

            if self._exiftool_path is None:
                self._exiftool_path = os.getenv("EXIFTOOL_PATH")

            # Still none? Check well-known paths
            if self._exiftool_path is None:
                self._exiftool_path = self._find_exiftool_path()

            # Register converters for successful browsing operations
            # Later registrations are tried first / take higher priority than earlier registrations
            # To this end, the most specific converters should appear below the most generic converters
            self._register_generic_converters()
            self._register_specific_converters()

            # Register Document Intelligence converter at the top of the stack if endpoint is provided
            self._register_document_intelligence_converter(kwargs)

            # Register Content Understanding converter at the top of the stack if endpoint is provided
            self._register_content_understanding_converter(kwargs)

            self._builtins_enabled = True
        else:
            warn("Built-in converters are already enabled.", RuntimeWarning)

    def _find_exiftool_path(self) -> Optional[str]:
        candidate = shutil.which("exiftool")
        if candidate:
            candidate = os.path.abspath(candidate)
            # normcase: Windows directories match in any letter case
            candidate_dir = os.path.normcase(os.path.dirname(candidate))
            if any(
                os.path.normcase(d) == candidate_dir
                for d in [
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
            ):
                return candidate
        return None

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

    def _register_document_intelligence_converter(self, kwargs: Dict[str, Any]) -> None:
        docintel_endpoint = kwargs.get("docintel_endpoint")
        if docintel_endpoint is not None:
            docintel_args = self._build_docintel_args(kwargs)
            self.register_converter(
                DocumentIntelligenceConverter(**docintel_args),
            )

    def _register_content_understanding_converter(self, kwargs: Dict[str, Any]) -> None:
        cu_endpoint = kwargs.get("cu_endpoint")
        if cu_endpoint is not None:
            cu_args = self._build_cu_args(kwargs)
            self.register_converter(
                ContentUnderstandingConverter(**cu_args),
            )

    def _build_docintel_args(self, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        docintel_args: Dict[str, Any] = {"endpoint": kwargs["docintel_endpoint"]}
        self._add_if_present(docintel_args, kwargs, "docintel_credential")
        self._add_if_present(docintel_args, kwargs, "docintel_file_types")
        self._add_if_present(docintel_args, kwargs, "docintel_api_version")
        self._add_if_present(docintel_args, kwargs, "docintel_model_id")
        self._add_if_present(docintel_args, kwargs, "docintel_features")
        self._add_if_present(docintel_args, kwargs, "docintel_query_fields")
        return docintel_args

    def _build_cu_args(self, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        cu_args: Dict[str, Any] = {"endpoint": kwargs["cu_endpoint"]}
        self._add_if_present(cu_args, kwargs, "cu_credential")
        self._add_if_present(cu_args, kwargs, "cu_analyzer_id")
        self._add_if_present(cu_args, kwargs, "cu_file_types")
        return cu_args

    def _add_if_present(self, args: Dict[str, Any], kwargs: Dict[str, Any], key: str) -> None:
        if key in kwargs:
            args[key] = kwargs[key]
