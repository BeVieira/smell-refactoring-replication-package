    def _get_stream_info_guesses(
        self, file_stream: BinaryIO, base_guess: StreamInfo
    ) -> List[StreamInfo]:
        """
        Given a base guess, attempt to guess or expand on the stream info using the stream content (via magika).
        """
        guesses: List[StreamInfo] = []

        # Enhance the base guess with information based on the extension or mimetype
        enhanced_guess = base_guess.copy_and_update()

        # Call magika to guess from the stream
        cur_pos = file_stream.tell()
        try:
            result = self._magika.identify_stream(file_stream)
            if result.status == "ok" and result.prediction.output.label != "unknown":
                # Add the compatible base guess
                guesses.append(
                    StreamInfo(
                        mimetype=base_guess.mimetype
                        or result.prediction.output.mime_type,
                        extension=base_guess.extension or self._get_extension(result),
                        charset=base_guess.charset or self._get_charset(result),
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

        return guesses

    def _get_extension(self, result):
        guessed_extension = None
        if len(result.prediction.output.extensions) > 0:
            guessed_extension = "." + result.prediction.output.extensions[0]
        return guessed_extension

    def _get_charset(self, result):
        charset = None
        if result.prediction.output.is_text:
            # Complete a split UTF-8 character at the sample boundary.
            file_stream.seek(cur_pos)
            stream_page = _read_charset_sample(file_stream)
            charset_result = charset_normalizer.from_bytes(stream_page).best()

            if charset_result is not None:
                charset = self._normalize_charset(charset_result.encoding)
        return charset
