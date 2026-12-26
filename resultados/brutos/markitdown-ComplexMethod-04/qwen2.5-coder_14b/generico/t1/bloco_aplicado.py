    import mimetypes
    from typing import BinaryIO, List

    class StreamInfo:
        def __init__(self, mimetype=None, extension=None, charset=None, filename=None, local_path=None, url=None):
            self.mimetype = mimetype
            self.extension = extension
            self.charset = charset
            self.filename = filename
            self.local_path = local_path
            self.url = url

        def copy_and_update(self, **kwargs):
            return StreamInfo(**{**self.__dict__, **kwargs})

    def _read_charset_sample(file_stream: BinaryIO):
        # Placeholder for actual implementation
        pass

    def _normalize_charset(charset: str) -> str:
        # Placeholder for actual implementation
        pass

    class StreamInfoGuesser:
        def __init__(self, magika):
            self._magika = magika

        def _get_stream_info_guesses(
            self, file_stream: BinaryIO, base_guess: StreamInfo
        ) -> List[StreamInfo]:
            guesses = []
            enhanced_guess = base_guess.copy_and_update()

            if base_guess.mimetype is None and base_guess.extension is not None:
                _m, _ = mimetypes.guess_type("placeholder" + base_guess.extension, strict=False)
                if _m is not None:
                    enhanced_guess = enhanced_guess.copy_and_update(mimetype=_m)

            if base_guess.mimetype is not None and base_guess.extension is None:
                _e = mimetypes.guess_all_extensions(base_guess.mimetype, strict=False)
                if _e:
                    enhanced_guess = enhanced_guess.copy_and_update(extension=_e[0])

            cur_pos = file_stream.tell()
            try:
                result = self._magika.identify_stream(file_stream)
                if result.status == "ok" and result.prediction.output.label != "unknown":
                    charset = None
                    if result.prediction.output.is_text:
                        file_stream.seek(cur_pos)
                        stream_page = _read_charset_sample(file_stream)
                        charset_result = charset_normalizer.from_bytes(stream_page).best()
                        if charset_result is not None:
                            charset = self._normalize_charset(charset_result.encoding)

                    guessed_extension = None
                    if result.prediction.output.extensions:
                        guessed_extension = "." + result.prediction.output.extensions[0]

                    compatible = True
                    if base_guess.mimetype is not None and base_guess.mimetype != result.prediction.output.mime_type:
                        compatible = False

                    if base_guess.extension is not None and base_guess.extension.lstrip(".") not in result.prediction.output.extensions:
                        compatible = False

                    if base_guess.charset is not None and self._normalize_charset(base_guess.charset) != charset:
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
            finally:
                file_stream.seek(cur_pos)

            return guesses
