    import re
    import sys
    from typing import BinaryIO, List, Union

    class FailedConversionAttempt:
        def __init__(self, converter, exc_info):
            self.converter = converter
            self.exc_info = exc_info

    class FileConversionException(Exception):
        def __init__(self, attempts):
            self.attempts = attempts
            super().__init__("File conversion failed with multiple attempts.")

    class UnsupportedFormatException(Exception):
        def __init__(self, message):
            super().__init__(message)

    class DocumentConverterResult:
        def __init__(self, text_content):
            self.text_content = text_content

    class StreamInfo:
        def __init__(self, extension=None, url=None):
            self.extension = extension
            self.url = url

    class ConverterRegistration:
        def __init__(self, converter, priority):
            self.converter = converter
            self.priority = priority

    class DocumentConverter:
        def __init__(self, converters, llm_client=None, llm_model=None, llm_prompt=None, style_map=None, exiftool_path=None):
            self._converters = converters
            self._llm_client = llm_client
            self._llm_model = llm_model
            self._llm_prompt = llm_prompt
            self._style_map = style_map
            self._exiftool_path = exiftool_path

        def _convert(
            self, *, file_stream: BinaryIO, stream_info_guesses: List[StreamInfo], **kwargs
        ) -> DocumentConverterResult:
            res: Union[None, DocumentConverterResult] = None
            failed_attempts: List[FailedConversionAttempt] = []
            sorted_registrations = sorted(self._converters, key=lambda x: x.priority)
            cur_pos = file_stream.tell()

            for stream_info in stream_info_guesses + [StreamInfo()]:
                for converter_registration in sorted_registrations:
                    converter = converter_registration.converter
                    assert cur_pos == file_stream.tell(), "File stream position should NOT change between guess iterations"

                    _kwargs = kwargs.copy()
                    self._add_global_options(_kwargs)
                    self._add_stream_info_options(_kwargs, stream_info)
                    _kwargs["_parent_converters"] = self._converters

                    _accepts = self._check_acceptance(converter, file_stream, stream_info, _kwargs)
                    if _accepts:
                        res = self._attempt_conversion(converter, file_stream, stream_info, _kwargs, failed_attempts, cur_pos)
                        if res:
                            res.text_content = self._normalize_text_content(res.text_content)
                            return res

            if failed_attempts:
                raise FileConversionException(attempts=failed_attempts)

            raise UnsupportedFormatException("Could not convert stream to Markdown. No converter attempted a conversion, suggesting that the filetype is simply not supported.")

        def _add_global_options(self, _kwargs):
            for key, value in [
                ("llm_client", self._llm_client),
                ("llm_model", self._llm_model),
                ("llm_prompt", self._llm_prompt),
                ("style_map", self._style_map),
                ("exiftool_path", self._exiftool_path),
            ]:
                if key not in _kwargs and value is not None:
                    _kwargs[key] = value

        def _add_stream_info_options(self, _kwargs, stream_info):
            if stream_info.extension:
                _kwargs["file_extension"] = stream_info.extension
            if stream_info.url:
                _kwargs["url"] = stream_info.url

        def _check_acceptance(self, converter, file_stream, stream_info, _kwargs):
            _accepts = False
            try:
                _accepts = converter.accepts(file_stream, stream_info, **_kwargs)
            except NotImplementedError:
                pass
            assert cur_pos == file_stream.tell(), f"{type(converter).__name__}.accept() should NOT change the file_stream position"
            return _accepts

        def _attempt_conversion(self, converter, file_stream, stream_info, _kwargs, failed_attempts, cur_pos):
            try:
                return converter.convert(file_stream, stream_info, **_kwargs)
            except Exception:
                failed_attempts.append(FailedConversionAttempt(converter=converter, exc_info=sys.exc_info()))
            finally:
                file_stream.seek(cur_pos)
            return None

        def _normalize_text_content(self, text_content):
            text_content = "\n".join([line.rstrip() for line in re.split(r"\r?\n", text_content)])
            text_content = re.sub(r"\n{3,}", "\n\n", text_content)
            return text_content
