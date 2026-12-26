    def _convert_helper(
        self, file_stream, stream_info, **kwargs
    ) -> Union[None, DocumentConverterResult]:
        res: Union[None, DocumentConverterResult] = None
        failed_attempts: List[FailedConversionAttempt] = []
        cur_pos = file_stream.tell()

        global_options = {
            "llm_client": self._llm_client,
            "llm_model": self._llm_model,
            "llm_prompt": self._llm_prompt,
            "style_map": self._style_map,
            "exiftool_path": self._exiftool_path,
        }

        for stream_info_guess in [stream_info] + [StreamInfo()]:
            for converter_registration in sorted(self._converters, key=lambda x: x.priority):
                converter = converter_registration.converter
                assert cur_pos == file_stream.tell(), "File stream position should NOT change between guess iterations"

                _kwargs = {k: v for k, v in kwargs.items()}
                _kwargs.update(global_options)

                if stream_info_guess is not None:
                    if stream_info_guess.extension is not None:
                        _kwargs["file_extension"] = stream_info_guess.extension

                    if stream_info_guess.url is not None:
                        _kwargs["url"] = stream_info_guess.url

                _accepts = False
                try:
                    _accepts = converter.accepts(file_stream, stream_info, **_kwargs)
                except NotImplementedError:
                    pass

                assert cur_pos == file_stream.tell(), f"{type(converter).__name__}.accept() should NOT change the file_stream position"

                if _accepts:
                    try:
                        res = converter.convert(file_stream, stream_info, **_kwargs)
                    except Exception:
                        failed_attempts.append(
                            FailedConversionAttempt(converter=converter, exc_info=sys.exc_info())
                        )
                    finally:
                        file_stream.seek(cur_pos)

                if res is not None:
                    normalize_content(res)
                    return res

        if len(failed_attempts) > 0:
            raise FileConversionException(attempts=failed_attempts)

        raise UnsupportedFormatException(
            "Could not convert stream to Markdown. No converter attempted a conversion, suggesting that the filetype is simply not supported."
        )

    def normalize_content(res: DocumentConverterResult):
        res.text_content = "\n".join([line.rstrip() for line in re.split(r"\r?\n", res.text_content)])
        res.text_content = re.sub(r"\n{3,}", "\n\n", res.text_content)

    def _convert(
        self, *, file_stream: BinaryIO, stream_info_guesses: List[StreamInfo], **kwargs
    ) -> DocumentConverterResult:
        return _convert_helper(self, file_stream, None, **kwargs) if not stream_info_guesses else _convert_helper(self, file_stream, stream_info_guesses[0], **kwargs)
