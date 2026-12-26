    def _get_stream_info_guesses(
        self, file_stream: BinaryIO, base_guess: StreamInfo
    ) -> List[StreamInfo]:
        guesses: List[StreamInfo] = []
        enhanced_guess = base_guess.copy_and_update()

        _guess_mimetype(file_stream, base_guess, enhanced_guess, guesses)
        _guess_extension(base_guess, enhanced_guess)
        _guess_charset(file_stream, base_guess, enhanced_guess, guesses)
        _magika_guess(file_stream, base_guess, enhanced_guess, guesses)

        return guesses

    def _guess_mimetype(file_stream: BinaryIO, base_guess: StreamInfo, enhanced_guess: StreamInfo, guesses: List[StreamInfo]):
        if base_guess.mimetype is None and base_guess.extension is not None:
            _m, _ = mimetypes.guess_type(
                "placeholder" + base_guess.extension, strict=False
            )
            if _m is not None:
                enhanced_guess = enhanced_guess.copy_and_update(mimetype=_m)

    def _guess_extension(base_guess: StreamInfo, enhanced_guess: StreamInfo):
        if base_guess.mimetype is not None and base_guess.extension is None:
            _e = mimetypes.guess_all_extensions(base_guess.mimetype, strict=False)
            if len(_e) > 0:
                enhanced_guess = enhanced_guess.copy_and_update(extension=_e[0])

    def _guess_charset(file_stream: BinaryIO, base_guess: StreamInfo, enhanced_guess: StreamInfo, guesses: List[StreamInfo]):
        if base_guess.charset is None and base_guess.mimetype is not None and base_guess.extension is not None:
            # Complete a split UTF-8 character at the sample boundary.
            file_stream.seek(0, 2)
            stream_page = _read_charset_sample(file_stream)
            file_stream.seek(0)
            charset_result = charset_normalizer.from_bytes(stream_page).best()

            if charset_result is not None:
                enhanced_guess = enhanced_guess.copy_and_update(charset=self._normalize_charset(charset_result.encoding))

    def _magika_guess(file_stream: BinaryIO, base_guess: StreamInfo, enhanced_guess: StreamInfo, guesses: List[StreamInfo]):
        cur_pos = file_stream.tell()
        try:
            result = self._magika.identify_stream(file_stream)
            if result.status == "ok" and result.prediction.output.label != "unknown":
                # If it's text, also guess the charset
                charset = None
                if result.prediction.output.is_text:
                    # Complete a split UTF-8 character at the sample boundary.
                    file_stream.seek(cur_pos)
                    stream_page = _read_charset_sample(file_stream)
                    charset_result = charset_normalizer.from_bytes(stream_page).best()

                    if charset_result is not None:
                        charset = self._normalize_charset(charset_result.encoding)

                # Normalize the first extension listed
                guessed_extension = None
                if len(result.prediction.output.extensions) > 0:
                    guessed_extension = "." + result.prediction.output.extensions[0]

                # Determine if the guess is compatible with the base guess
                compatible = True
                if (
                    base_guess.mimetype is not None
                    and base_guess.mimetype != result.prediction.output.mime_type
                ):
                    compatible = False

                if (
                    base_guess.extension is not None
                    and base_guess.extension.lstrip(".")
                    not in result.prediction.output.extensions
                ):
                    compatible = False

                if (
                    base_guess.charset is not None
                    and self._normalize_charset(base_guess.charset) != charset
                ):
                    compatible = False

                if compatible:
                    # Add the compatible base guess
                    guesses.append(
                        StreamInfo(
                            mimetype=base_guess.mimetype
                            or result.prediction.output.mime_type,
                            extension=base_guess.extension or guessed_extension,
                            charset=base_guess.charset or charset,
                            filename=base_guess.filename,
                            local_path=base_guess.local_path,
                            url=base_guess.url,
                        )
                    )
                else:
                    # The magika guess was incompatible with the base guess, so add both guesses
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
                # There were no other guesses, so just add the base guess
                guesses.append(enhanced_guess)
        finally:
            file_stream.seek(cur_pos)
