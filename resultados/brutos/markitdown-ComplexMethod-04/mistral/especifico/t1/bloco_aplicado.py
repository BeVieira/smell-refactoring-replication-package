    def _get_stream_info_guesses(
            self, file_stream: BinaryIO, base_guess: StreamInfo
    ) -> List[StreamInfo]:
        guesses = []
        enhanced_guess = base_guess.copy_and_update()

        _get_extension_mimetype(enhanced_guess, file_stream)
        _get_mimetype_extension(enhanced_guess, file_stream)

        _guess_from_magika(enhanced_guess, file_stream, guesses)

        return guesses

    def _get_extension_mimetype(enhanced_guess: StreamInfo, file_stream: BinaryIO):
        if enhanced_guess.mimetype is None and enhanced_guess.extension is not None:
            _m, _ = mimetypes.guess_type(
                "placeholder" + enhanced_guess.extension, strict=False
            )
            if _m is not None:
                enhanced_guess = enhanced_guess.copy_and_update(mimetype=_m)

    def _get_mimetype_extension(enhanced_guess: StreamInfo, file_stream: BinaryIO):
        if enhanced_guess.mimetype is not None and enhanced_guess.extension is None:
            _e = mimetypes.guess_all_extensions(enhanced_guess.mimetype, strict=False)
            if len(_e) > 0:
                enhanced_guess = enhanced_guess.copy_and_update(extension=_e[0])

    def _guess_from_magika(enhanced_guess: StreamInfo, file_stream: BinaryIO, guesses: List[StreamInfo]):
        cur_pos = file_stream.tell()
        try:
            result = self._magika.identify_stream(file_stream)
            if result.status == "ok" and result.prediction.output.label != "unknown":
                _guess_charset(result, enhanced_guess, guesses)
                _add_compatible_guess(result, enhanced_guess, guesses)
                _add_incompatible_guess(result, enhanced_guess, guesses)
        finally:
            file_stream.seek(cur_pos)

    def _guess_charset(result, enhanced_guess: StreamInfo, guesses: List[StreamInfo]):
            if result.prediction.output.is_text:
                file_stream.seek(cur_pos)
                stream_page = _read_charset_sample(file_stream)
                charset_result = charset_normalizer.from_bytes(stream_page).best()

                if charset_result is not None:
                    enhanced_guess = enhanced_guess.copy_and_update(charset=self._normalize_charset(charset_result.encoding))

    def _add_compatible_guess(result, enhanced_guess: StreamInfo, guesses: List[StreamInfo]):
            if result.prediction.output.mime_type == enhanced_guess.mimetype:
                guesses.append(
                    StreamInfo(
                        mimetype=result.prediction.output.mime_type,
                        extension=enhanced_guess.extension,
                        charset=enhanced_guess.charset,
                        filename=enhanced_guess.filename,
                        local_path=enhanced_guess.local_path,
                        url=enhanced_guess.url,
                    )
                )

    def _add_incompatible_guess(result, enhanced_guess: StreamInfo, guesses: List[StreamInfo]):
            if enhanced_guess.extension is not None:
                guessed_extension = "." + result.prediction.output.extensions[0]
                guesses.append(
                    StreamInfo(
                        mimetype=result.prediction.output.mime_type,
                        extension=guessed_extension,
                        charset=enhanced_guess.charset,
                        filename=enhanced_guess.filename,
                        local_path=enhanced_guess.local_path,
                        url=enhanced_guess.url,
                    )
                )
