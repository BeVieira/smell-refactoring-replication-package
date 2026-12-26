    def enable_builtins(self, **kwargs) -> None:
        """
        Enable and register built-in converters.
        Built-in converters are enabled by default.
        This method should only be called once, if built-ins were initially disabled.
        """
        if not self._builtins_enabled:
            self._configure_converters(**kwargs)
            self._builtins_enabled = True
        else:
            warn("Built-in converters are already enabled.", RuntimeWarning)

    def _configure_converters(self, **kwargs):
        self._register_basic_converters()
        self._register_docintel_converter(kwargs)
        self._register_content_understanding_converter(kwargs)

    def _register_basic_converters(self):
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
