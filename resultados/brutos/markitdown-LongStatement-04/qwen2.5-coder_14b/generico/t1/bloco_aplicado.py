    import os
    import shutil
    from typing import Any, Dict, Optional

    class ConverterRegistry:
        def __init__(self):
            self.converters = []

        def register_converter(self, converter, priority=None):
            if priority is not None:
                self.converters.insert(0, (priority, converter))
            else:
                self.converters.append(converter)

        def get_converters(self):
            return sorted(self.converters, key=lambda x: x[0], reverse=True)

    class Converter:
        def convert(self, data):
            raise NotImplementedError

    class PlainTextConverter(Converter):
        def convert(self, data):
            # Implementation for plain text conversion
            pass

    class ZipConverter(Converter):
        def __init__(self, markitdown):
            self.markitdown = markitdown

        def convert(self, data):
            # Implementation for zip conversion
            pass

    class HtmlConverter(Converter):
        def convert(self, data):
            # Implementation for HTML conversion
            pass

    class RssConverter(Converter):
        def convert(self, data):
            # Implementation for RSS conversion
            pass

    class WikipediaConverter(Converter):
        def convert(self, data):
            # Implementation for Wikipedia conversion
            pass

    class YouTubeConverter(Converter):
        def convert(self, data):
            # Implementation for YouTube conversion
            pass

    class BingSerpConverter(Converter):
        def convert(self, data):
            # Implementation for Bing SERP conversion
            pass

    class DocxConverter(Converter):
        def convert(self, data):
            # Implementation for DOCX conversion
            pass

    class XlsxConverter(Converter):
        def convert(self, data):
            # Implementation for XLSX conversion
            pass

    class XlsConverter(Converter):
        def convert(self, data):
            # Implementation for XLS conversion
            pass

    class PptxConverter(Converter):
        def convert(self, data):
            # Implementation for PPTX conversion
            pass

    class AudioConverter(Converter):
        def convert(self, data):
            # Implementation for audio conversion
            pass

    class ImageConverter(Converter):
        def convert(self, data):
            # Implementation for image conversion
            pass

    class IpynbConverter(Converter):
        def convert(self, data):
            # Implementation for IPYNB conversion
            pass

    class PdfConverter(Converter):
        def convert(self, data):
            # Implementation for PDF conversion
            pass

    class OutlookMsgConverter(Converter):
        def convert(self, data):
            # Implementation for Outlook MSG conversion
            pass

    class EpubConverter(Converter):
        def convert(self, data):
            # Implementation for EPUB conversion
            pass

    class CsvConverter(Converter):
        def convert(self, data):
            # Implementation for CSV conversion
            pass

    class DocumentIntelligenceConverter(Converter):
        def __init__(self, **kwargs):
            self.kwargs = kwargs

        def convert(self, data):
            # Implementation for Document Intelligence conversion
            pass

    class ContentUnderstandingConverter(Converter):
        def __init__(self, **kwargs):
            self.kwargs = kwargs

        def convert(self, data):
            # Implementation for Content Understanding conversion
            pass

    class ConverterManager:
        def __init__(self):
            self._builtins_enabled = False
            self._llm_client = None
            self._llm_model = None
            self._llm_prompt = None
            self._exiftool_path = None
            self._style_map = None
            self.converter_registry = ConverterRegistry()

        def enable_builtins(self, **kwargs) -> None:
            if not self._builtins_enabled:
                self._llm_client = kwargs.get("llm_client")
                self._llm_model = kwargs.get("llm_model")
                self._llm_prompt = kwargs.get("llm_prompt")
                self._exiftool_path = kwargs.get("exiftool_path")
                self._style_map = kwargs.get("style_map")

                if self._exiftool_path is None:
                    self._exiftool_path = os.getenv("EXIFTOOL_PATH")

                if self._exiftool_path is None:
                    candidate = shutil.which("exiftool")
                    if candidate:
                        candidate = os.path.abspath(candidate)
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
                            self._exiftool_path = candidate

                self.converter_registry.register_converter(
                    PlainTextConverter(), priority=PRIORITY_GENERIC_FILE_FORMAT
                )
                self.converter_registry.register_converter(
                    ZipConverter(markitdown=self), priority=PRIORITY_GENERIC_FILE_FORMAT
                )
                self.converter_registry.register_converter(
                    HtmlConverter(), priority=PRIORITY_GENERIC_FILE_FORMAT
                )
                self.converter_registry.register_converter(RssConverter())
                self.converter_registry.register_converter(WikipediaConverter())
                self.converter_registry.register_converter(YouTubeConverter())
                self.converter_registry.register_converter(BingSerpConverter())
                self.converter_registry.register_converter(DocxConverter())
                self.converter_registry.register_converter(XlsxConverter())
                self.converter_registry.register_converter(XlsConverter())
                self.converter_registry.register_converter(PptxConverter())
                self.converter_registry.register_converter(AudioConverter())
                self.converter_registry.register_converter(ImageConverter())
                self.converter_registry.register_converter(IpynbConverter())
                self.converter_registry.register_converter(PdfConverter())
                self.converter_registry.register_converter(OutlookMsgConverter())
                self.converter_registry.register_converter(EpubConverter())
                self.converter_registry.register_converter(CsvConverter())

                docintel_endpoint = kwargs.get("docintel_endpoint")
                if docintel_endpoint is not None:
                    docintel_args = self._build_args(
                        kwargs,
                        "docintel_",
                        ["endpoint", "credential", "file_types", "api_version", "model_id", "features", "query_fields"]
                    )
                    self.converter_registry.register_converter(
                        DocumentIntelligenceConverter(**docintel_args),
                    )

                cu_endpoint = kwargs.get("cu_endpoint")
                if cu_endpoint is not None:
                    cu_args = self._build_args(
                        kwargs,
                        "cu_",
                        ["endpoint", "credential", "analyzer_id", "file_types"]
                    )
                    self.converter_registry.register_converter(
                        ContentUnderstandingConverter(**cu_args),
                    )

                self._builtins_enabled = True
            else:
                warn("Built-in converters are already enabled.", RuntimeWarning)

        def _build_args(self, kwargs, prefix, keys):
            return {key[len(prefix):]: kwargs[key] for key in keys if prefix + key in kwargs}

    # Example usage
    manager = ConverterManager()
    manager.enable_builtins(llm_client="client", llm_model="model", llm_prompt="prompt")
