    class DocumentConverter:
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

                    _kwargs = self._prepare_kwargs(kwargs)
                    _kwargs["_parent_converters"] = self._converters
                    _kwargs = self._add_legacy_kwargs(_kwargs, stream_info)

                    _accepts = self._check_converter_accepts(converter, file_stream, stream_info, **_kwargs)
                    assert cur_pos == file_stream.tell(), f"{type(converter).__name__}.accept() should NOT change the file_stream position"

                    if _accepts:
                        try:
                            res = converter.convert(file_stream, stream_info, **_kwargs)
                        except Exception:
                            failed_attempts.append(FailedConversionAttempt(converter=converter, exc_info=sys.exc_info()))
                        finally:
                            file_stream.seek(cur_pos)

                    if res is not None:
                        res.text_content = self._normalize_text_content(res.text_content)
                        return res

            if len(failed_attempts) > 0:
                raise FileConversionException(attempts=failed_attempts)

            raise UnsupportedFormatException("Could not convert stream to Markdown. No converter attempted a conversion, suggesting that the filetype is simply not supported.")

        def _prepare_kwargs(self, kwargs):
            _kwargs = kwargs.copy()
            if "llm_client" not in _kwargs and self._llm_client is not None:
                _kwargs["llm_client"] = self._llm_client
            if "llm_model" not in _kwargs and self._llm_model is not None:
                _kwargs["llm_model"] = self._llm_model
            if "llm_prompt" not in _kwargs and self._llm_prompt is not None:
                _kwargs["llm_prompt"] = self._llm_prompt
            if "style_map" not in _kwargs and self._style_map is not None:
                _kwargs["style_map"] = self._style_map
            if "exiftool_path" not in _kwargs and self._exiftool_path is not None:
                _kwargs["exiftool_path"] = self._exiftool_path
            return _kwargs

        def _add_legacy_kwargs(self, _kwargs, stream_info):
            if stream_info is not None:
                if stream_info.extension is not None:
                    _kwargs["file_extension"] = stream_info.extension
                if stream_info.url is not None:
                    _kwargs["url"] = stream_info.url
            return _kwargs

        def _check_converter_accepts(self, converter, file_stream, stream_info, **kwargs):
            try:
                return converter.accepts(file_stream, stream_info, **kwargs)
            except NotImplementedError:
                return False

        def _normalize_text_content(self, text_content):
            text_content = "\n".join([line.rstrip() for line in re.split(r"\r?\n", text_content)])
            text_content = re.sub(r"\n{3,}", "\n\n", text_content)
            return text_content
