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

            self._register_builtin_converters()

            self._builtins_enabled = True
        else:
            warn("Built-in converters are already enabled.", RuntimeWarning)

        def _register_builtin_converters(self):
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

            docintel_endpoint = kwargs.get("docintel_endpoint")
            if docintel_endpoint is not None:
                self.register_converter(
                    DocumentIntelligenceConverter(
                        endpoint=docintel_endpoint,
                        credential=kwargs.get("docintel_credential"),
                        model_id=kwargs.get("docintel_model_id"),
                        features=kwargs.get("docintel_features"),
                        query_fields=kwargs.get("docintel_query_fields"),
                    ),
                )

            cu_endpoint = kwargs.get("cu_endpoint")
            if cu_endpoint is not None:
                self.register_converter(
                    ContentUnderstandingConverter(
                        endpoint=cu_endpoint,
                        credential=kwargs.get("cu_credential"),
                        analyzer_id=kwargs.get("cu_analyzer_id"),
                        file_types=kwargs.get("cu_file_types"),
                    ),
                )
