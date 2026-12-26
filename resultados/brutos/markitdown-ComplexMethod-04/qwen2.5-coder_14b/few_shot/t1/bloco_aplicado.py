    def _get_stream_info_guesses(
        self, file_stream: BinaryIO, base_guess: StreamInfo
    ) -> List[StreamInfo]:
        """
        Given a base guess, attempt to guess or expand on the stream info using the stream content (via magika).
        """
        guesses: List[StreamInfo] = []

        # Enhance the base guess with information based on the extension or mimetype
        enhanced_guess = base_guess.copy_and_update()

        # If there's an extension and no mimetype, try to guess the mimetype
        if base_guess.mimetype is None and base_guess.extension is not None:
            enhanced_guess = self._guess_mimetype_from_extension(enhanced_guess)

        # If there's a mimetype and no extension, try to guess the extension
        if base_guess.mimetype is not None and base_guess.extension is None:
            enhanced_guess = self._guess_extension_from_mimetype(enhanced_guess)

        # Call magika to guess from the stream
        cur_pos = file_stream.tell()
        try:
            result = self._magika.identify_stream(file_stream)
            if result.status == "ok" and result.prediction.output.label != "unknown":
                # If it's text, also guess the charset
                charset = self._guess_charset(file_stream, result) if result.prediction.output.is_text else None

                # Normalize the first extension listed
                guessed_extension = self._normalize_extension(result)

                # Determine if the guess is compatible with the base guess
                compatible = self._is_compatible(base_guess, result, charset, guessed_extension)

                if compatible:
                    # Add the compatible base guess
                    guesses.append(self._create_stream_info(base_guess, result, charset, guessed_extension))
                else:
                    # The magika guess was incompatible with the base guess, so add both guesses
                    guesses.append(enhanced_guess)
                    guesses.append(self._create_stream_info(result, charset, guessed_extension))
            else:
                # There were no other guesses, so just add the base guess
                guesses.append(enhanced_guess)
        finally:
            file_stream.seek(cur_pos)

        return guesses

    def _guess_mimetype_from_extension(self, guess: StreamInfo) -> StreamInfo:
        _m, _ = mimetypes.guess_type("placeholder" + guess.extension, strict=False)
        if _m is not None:
            return guess.copy_and_update(mimetype=_m)
        return guess

    def _guess_extension_from_mimetype(self, guess: StreamInfo) -> StreamInfo:
        _e = mimetypes.guess_all_extensions(guess.mimetype, strict=False)
        if len(_e) > 0:
            return guess.copy_and_update(extension=_e[0])
        return guess

    def _guess_charset(self, file_stream: BinaryIO, result: Any) -> Optional[str]:
        file_stream.seek(file_stream.tell())
        stream_page = _read_charset_sample(file_stream)
        charset_result = charset_normalizer.from_bytes(stream_page).best()
        return self._normalize_charset(charset_result.encoding) if charset_result is not None else None

    def _normalize_extension(self, result: Any) -> Optional[str]:
        if len(result.prediction.output.extensions) > 0:
            return "." + result.prediction.output.extensions[0]
        return None

    def _is_compatible(
        self, base_guess: StreamInfo, result: Any, charset: Optional[str], guessed_extension: Optional[str]
    ) -> bool:
        compatible = True
        if base_guess.mimetype is not None and base_guess.mimetype != result.prediction.output.mime_type:
            compatible = False
        if base_guess.extension is not None and base_guess.extension.lstrip(".") not in result.prediction.output.extensions:
            compatible = False
        if base_guess.charset is not None and self._normalize_charset(base_guess.charset) != charset:
            compatible = False
        return compatible

    def _create_stream_info(
        self, guess: StreamInfo, result: Any, charset: Optional[str], guessed_extension: Optional[str]
    ) -> StreamInfo:
        return StreamInfo(
            mimetype=guess.mimetype or result.prediction.output.mime_type,
            extension=guess.extension or guessed_extension,
            charset=guess.charset or charset,
            filename=guess.filename,
            local_path=guess.local_path,
            url=guess.url,
        )
