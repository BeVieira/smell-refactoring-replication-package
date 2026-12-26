    def enable_builtins(self, **kwargs) -> None:
        """
        Enable and register built-in converters.
        Built-in converters are enabled by default.
        This method should only be called once, if built-ins were initially disabled.
        """
        if not self._builtins_enabled:
            self._llm_client = kwargs.get("llm_client")
            self._llm_model = kwargs.get("llm_model")
            self._llm_prompt = kwargs.get("llm_prompt")
            self._exiftool_path = kwargs.get("exiftool_path")
            self._style_map = kwargs.get("style_map")

            self._register_converters()

            self._builtins_enabled = True
        else:
            warn("Built-in converters are already enabled.", RuntimeWarning)

        def _register_converters(self):
            self.register_converter(PlainTextConverter(), priority=PRIORITY_GENERIC_FILE_FORMAT)
            self.register_converter(ZipConverter(markitdown=self), priority=PRIORITY_GENERIC_FILE_FORMAT)
            self.register_converter(HtmlConverter())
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

            self._register_docintel_converter(kwargs)
            self._register_content_understanding_converter(kwargs)

        def _register_docintel_converter(self, kwargs):
            docintel_endpoint = kwargs.get("docintel_endpoint")
            if docintel_endpoint is not None:
                docintel_args: Dict[str, Any] = {}
                docintel_args["endpoint"] = docintel_endpoint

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

                self.register_converter(
                    DocumentIntelligenceConverter(**docintel_args),
                )

        def _register_content_understanding_converter(self, kwargs):
            cu_endpoint = kwargs.get("cu_endpoint")
            if cu_endpoint is not None:
                cu_args: Dict[str, Any] = {}
                cu_args["endpoint"] = cu_endpoint

                cu_credential = kwargs.get("cu_credential")
                if cu_credential is not None:
                    cu_args["credential"] = cu_credential

                cu_analyzer_id = kwargs.get("cu_analyzer_id")
                if cu_analyzer_id is not None:
                    cu_args["analyzer_id"] = cu_analyzer_id

                cu_file_types = kwargs.get("cu_file_types")
                if cu_file_types is not None:
                    cu_args["file_types"] = cu_file_types

                self.register_converter(
                    ContentUnderstandingConverter(**cu_args),
                )
