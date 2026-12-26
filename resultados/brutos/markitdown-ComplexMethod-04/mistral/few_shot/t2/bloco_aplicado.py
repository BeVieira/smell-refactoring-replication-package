    def _guess_stream_info(
        self, file_stream: BinaryIO, base_guess: StreamInfo
    ) -> List[StreamInfo]:
        guesses = []
        enhanced_guess = base_guess.copy_and_update()

        self._guess_mimetype(file_stream, base_guess, enhanced_guess)
        self._guess_extension(base_guess, enhanced_guess)
        self._guess_charset(file_stream, base_guess, enhanced_guess, guesses)
        self._magika_guess_helper(file_stream, base_guess, enhanced_guess, guesses)

        return guesses

    def _magika_guess_helper(
        self, file_stream: BinaryIO, base_guess: StreamInfo, enhanced_guess: StreamInfo, guesses: List[StreamInfo]
    ):
        cur_pos = file_stream.tell()
        try:
            result = self._magika.identify_stream(file_stream)
            if result.status == "ok":
                self._process_magika_guess(result, base_guess, enhanced_guess, guesses, cur_pos)
        finally:
            file_stream.seek(cur_pos)

    def _process_magika_guess(
        self, result, base_guess, enhanced_guess, guesses, cur_pos
    ):
            if result.prediction.output.label != "unknown":
                charset = None
                guessed_extension = None
                compatible = True

                if result.prediction.output.is_text:
                    charset = self._normalize_charset(
                        self._read_charset_sample(file_stream).best().encoding
                    )

                guessed_extension = "." + result.prediction.output.extensions[0]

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
