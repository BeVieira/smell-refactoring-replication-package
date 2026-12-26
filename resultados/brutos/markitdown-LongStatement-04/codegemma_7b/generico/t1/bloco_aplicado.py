    class ConverterRegistry:
        def __init__(self):
            self._converters = []
            self._builtins_enabled = False

        def enable_builtins(self, **kwargs) -> None:
            if not self._builtins_enabled:
                self._register_builtin_converters(**kwargs)
                self._builtins_enabled = True
            else:
                warn("Built-in converters are already enabled.", RuntimeWarning)

        def _register_builtin_converters(self, **kwargs):
            # Register built-in converters
            self.register_converter(PlainTextConverter())
            self.register_converter(ZipConverter(markitdown=self))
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

            # Register Document Intelligence converter
            self._register_docintel_converter(**kwargs)

            # Register Content Understanding converter
            self._register_cu_converter(**kwargs)

        def _register_docintel_converter(self, **kwargs):
            docintel_endpoint = kwargs.get("docintel_endpoint")
            if docintel_endpoint is not None:
                self.register_converter(DocumentIntelligenceConverter(**kwargs))

        def _register_cu_converter(self, **kwargs):
            cu_endpoint = kwargs.get("cu_endpoint")
            if cu_endpoint is not None:
                self.register_converter(ContentUnderstandingConverter(**kwargs))

        def register_converter(self, converter, priority=None):
            self._converters.append((converter, priority))
            self._converters.sort(key=lambda x: x[1] if x[1] else float('inf'))
