    from typing import List, Union, Dict, Any
    import sys
    import re

    class FailedConversionAttempt:
        def __init__(self, converter: Any, exc_info: tuple):
            self.converter = converter
            self.exc_info = exc_info

    class FileConversionException(Exception):
        def __init__(self, attempts: List[FailedConversionAttempt]):
            self.attempts = attempts

    class UnsupportedFormatException(Exception):
        pass

    class DocumentConverterResult:
        def __init__(self, text_content: str = None):
            self.text_content = text_content

        def normalize(self):
            self.text_content = "\n".join([line.rstrip() for line in re.split(r"\r?\n", self.text_content)])
            self.text_content = re.sub(r"\n{3,}", "\n\n", self.text_content)

    class ConverterRegistration:
        def __init__(self, converter, priority: int):
            self.converter = converter
            self.priority = priority

    class DocumentConverter:
        def __init__(
            self,
            llm_client: Any = None,
            llm_model: Any = None,
            llm_prompt: str = None,
            style_map: Dict[str, str] = None,
            exiftool_path: str = None,
        ):
            self._llm_client = llm_client
            self._llm_model = llm_model
            self._llm_prompt = llm_prompt
            self._style_map = style_map
            self._exiftool_path = exiftool_path
            self._converters = []

        def register_converter(self, converter: Any, priority: int):
            self._converters.append(ConverterRegistration(converter, priority))

        def _convert(
            self,
            file_stream: BinaryIO,
            stream_info_guesses: List[StreamInfo],
            **kwargs,
        ) -> DocumentConverterResult:
            res = None
            failed_attempts = []
            sorted_registrations = sorted(self._converters, key=lambda x: x.priority)
            cur_pos = file_stream.tell()

            for stream_info in stream_info_guesses + [StreamInfo()]:
                for converter_registration in sorted_registrations:
                    converter = converter_registration.converter
                    assert cur_pos == file_stream.tell(), "File stream position should NOT change between guess iterations"

                    kwargs_copy = {k: v for k, v in kwargs.items()}

                    if self._llm_client is not None:
                        kwargs_copy["llm_client"] = self._llm_client
                    if self._llm_model is not None:
                        kwargs_copy["llm_model"] = self._llm_model
                    if self._llm_prompt is not None:
                        kwargs_copy["llm_prompt"] = self._llm_prompt
                    if self._style_map is not None:
                        kwargs_copy["style_map"] = self._style_map
                    if self._exiftool_path is not None:
                        kwargs_copy["exiftool_path"] = self._exiftool_path

                    kwargs_copy["_parent_converters"] = self._converters

                    if stream_info is not None:
                        if stream_info.extension is not None:
                            kwargs_copy["file_extension"] = stream_info.extension
                        if stream_info.url is not None:
                            kwargs_copy["url"] = stream_info.url

                    accepts = False
                    try:
                        accepts = converter.accepts(file_stream, stream_info, **kwargs_copy)
                    except NotImplementedError:
                        pass

                    assert cur_pos == file_stream.tell(), f"{type(converter).__name__}.accept() should NOT change the file_stream position"

                    if accepts:
                        try:
                            res = converter.convert(file_stream, stream_info, **kwargs_copy)
                            res.normalize()
                            return res
                        except Exception:
                            failed_attempts.append(
                                FailedConversionAttempt(converter, sys.exc_info())
                            )

            if len(failed_attempts) > 0:
                raise FileConversionException(failed_attempts)

            raise UnsupportedFormatException(
                "Could not convert stream to Markdown. No converter attempted a conversion, suggesting that the filetype is simply not supported."
            )
