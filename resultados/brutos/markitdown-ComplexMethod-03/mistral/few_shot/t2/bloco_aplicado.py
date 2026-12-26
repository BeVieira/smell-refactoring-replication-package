    def _convert(
        self,
        file_stream: BinaryIO,
        stream_info_guesses: List[StreamInfo],
        **kwargs
    ) -> DocumentConverterResult:
        res: Union[None, DocumentConverterResult] = None
        failed_attempts: List[FailedConversionAttempt] = []

        cur_pos = file_stream.tell()

        stream_info = stream_info_guesses + [StreamInfo()]
        converter_kwargs = {
            k: v for k, v in kwargs.items()
            if k not in {"llm_client", "llm_model", "llm_prompt", "style_map", "exiftool_path"}
        }

        if self._llm_client is not None:
            converter_kwargs["llm_client"] = self._llm_client

        if self._llm_model is not None:
            converter_kwargs["llm_model"] = self._llm_model

        if self._llm_prompt is not None:
            converter_kwargs["llm_prompt"] = self._llm_prompt

        if self._style_map is not None:
            converter_kwargs["style_map"] = self._style_map

        if self._exiftool_path is not None:
            converter_kwargs["exiftool_path"] = self._exiftool_path

        for stream_info_ in stream_info:
            if stream_info_ is not None:
                if stream_info_.extension is not None:
                    converter_kwargs["file_extension"] = stream_info_.extension

                if stream_info_.url is not None:
                    converter_kwargs["url"] = stream_info_.url

        for converter_registration in sorted(self._converters, key=lambda x: x.priority):
            converter = converter_registration.converter
            _accepts = False

            try:
                _accepts = converter.accepts(file_stream, stream_info_, **converter_kwargs)
            except NotImplementedError:
                pass

            if _accepts:
                try:
                    res = converter.convert(file_stream, stream_info_, **converter_kwargs)
                except Exception:
                    failed_attempts.append(
                        FailedConversionAttempt(converter=converter, exc_info=sys.exc_info())
                    )
                finally:
                    file_stream.seek(cur_pos)

        if res is not None:
            res.text_content = "\n".join(
                [line.rstrip() for line in re.split(r"\r?\n", res.text_content)]
            )
            res.text_content = re.sub(r"\n{3,}", "\n\n", res.text_content)
            return res

        if len(failed_attempts) > 0:
            raise FileConversionException(attempts=failed_attempts)

        raise UnsupportedFormatException(
            "Could not convert stream to Markdown. No converter attempted a conversion, suggesting that the filetype is simply not supported."
        )
