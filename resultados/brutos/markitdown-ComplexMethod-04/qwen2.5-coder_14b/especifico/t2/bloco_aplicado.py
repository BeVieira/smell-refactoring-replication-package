    def _get_stream_info_guesses(
        self, file_stream: BinaryIO, base_guess: StreamInfo
    ) -> List[StreamInfo]:
        """
        Given a base guess, attempt to guess or expand on the stream info using the stream content (via magika).
        """
        guesses: List[StreamInfo] = []

        # Enhance the base guess with information based on the extension or mimetype
        enhanced_guess = base_guess.copy_and_update()

        self._update_mimetype_from_extension(enhanced_guess)
        self._update_extension_from_mimetype(enhanced_guess)

        # Call magika to guess from the stream
        cur_pos = file_stream.tell()
        try:
            result = self._magika.identify_stream(file_stream)
            if result.status == "ok" and result.prediction.output.label != "unknown":
                charset = self._guess_charset(file_stream, cur_pos) if result.prediction.output.is_text else None
                guessed_extension = self._guess_extension(result)

                if self._is_compatible(base_guess, result, guessed_extension, charset):
                    guesses.append(
                        StreamInfo(
                            mimetype=base_guess.mimetype or result.prediction.output.mime_type,
                            extension=base_guess.extension or guessed_extension,
                            charset=base_guess.charset or charset,
                            filename=base_guess.filename,
                            local_path=base_guess.local_path,
                            url=base_guess.url,
                        )
                    )
                else:
                    guesses.append(enhanced_guess)
                    guesses.append(
                        StreamInfo(
                            mimetype=result.prediction.output.mime_type,
                            extension=guessed_extension,
                            charset=charset,
                            filename=base_guess.filename,
                            local_path=base_guess.local_path,
                            url=base_guess.url,
                        )
                    )
            else:
                guesses.append(enhanced_guess)
        finally:
            file_stream.seek(cur_pos)

        return guesses

    def _update_mimetype_from_extension(self, guess: StreamInfo):
        if guess.mimetype is None and guess.extension is not None:
            _m, _ = mimetypes.guess_type("placeholder" + guess.extension, strict=False)
            if _m is not None:
                guess = guess.copy_and_update(mimetype=_m)

    def _update_extension_from_mimetype(self, guess: StreamInfo):
        if guess.mimetype is not None and guess.extension is None:
            _e = mimetypes.guess_all_extensions(guess.mimetype, strict=False)
            if len(_e) > 0:
                guess = guess.copy_and_update(extension=_e[0])

    def _guess_charset(self, file_stream: BinaryIO, cur_pos: int) -> Optional[str]:
        file_stream.seek(cur_pos)
        stream_page = _read_charset_sample(file_stream)
        charset_result = charset_normalizer.from_bytes(stream_page).best()
        return self._normalize_charset(charset_result.encoding) if charset_result is not None else None

    def _guess_extension(self, result) -> Optional[str]:
        if len(result.prediction.output.extensions) > 0:
            return "." + result.prediction.output.extensions[0]
        return None

    def _is_compatible(self, base_guess: StreamInfo, result, guessed_extension: Optional[str], charset: Optional[str]) -> bool:
        return (
            self._check_mimetype_compatibility(base_guess, result)
            and self._check_extension_compatibility(base_guess, guessed_extension)
            and self._check_charset_compatibility(base_guess, charset)
        )

    def _check_mimetype_compatibility(self, base_guess: StreamInfo, result) -> bool:
        return base_guess.mimetype is None or base_guess.mimetype == result.prediction.output.mime_type

    def _check_extension_compatibility(self, base_guess: StreamInfo, guessed_extension: Optional[str]) -> bool:
        return base_guess.extension is None or base_guess.extension.lstrip(".") in result.prediction.output.extensions

    def _check_charset_compatibility(self, base_guess: StreamInfo, charset: Optional[str]) -> bool:
        return base_guess.charset is None or self._normalize_charset(base_guess.charset) == charset
