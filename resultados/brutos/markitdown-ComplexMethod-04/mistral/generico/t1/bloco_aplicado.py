    from typing import List, Optional
    import mimetypes
    from io import BinaryIO

    class StreamInfo:
        def __init__(
            self,
            mimetype: Optional[str] = None,
            extension: Optional[str] = None,
            charset: Optional[str] = None,
            filename: Optional[str] = None,
            local_path: Optional[str] = None,
            url: Optional[str] = None,
        ):
            self.mimetype = mimetype
            self.extension = extension
            self.charset = charset
            self.filename = filename
            self.local_path = local_path
            self.url = url

        def copy_and_update(self, **kwargs):
            return StreamInfo(
                mimetype=self.mimetype if "mimetype" not in kwargs else kwargs["mimetype"],
                extension=self.extension if "extension" not in kwargs else kwargs["extension"],
                charset=self.charset if "charset" not in kwargs else kwargs["charset"],
                filename=self.filename if "filename" not in kwargs else kwargs["filename"],
                local_path=self.local_path if "local_path" not in kwargs else kwargs["local_path"],
                url=self.url if "url" not in kwargs else kwargs["url"],
            )

    def _get_stream_info_guesses(
        self, file_stream: BinaryIO, base_guess: StreamInfo
    ) -> List[StreamInfo]:
        guesses = []

        enhanced_guess = base_guess.copy_and_update()

        if base_guess.mimetype is None and base_guess.extension is not None:
            _, mimetype = mimetypes.guess_type("placeholder" + base_guess.extension, strict=False)
            if mimetype is not None:
                enhanced_guess = enhanced_guess.copy_and_update(mimetype=mimetype)

        if base_guess.mimetype is not None and base_guess.extension is None:
            extensions = mimetypes.guess_all_extensions(base_guess.mimetype, strict=False)
            if len(extensions) > 0:
                enhanced_guess = enhanced_guess.copy_and_update(extension=extensions[0])

        cur_pos = file_stream.tell()
        try:
            result = self._magika.identify_stream(file_stream)
            if result.status == "ok" and result.prediction.output.label != "unknown":
                result_mimetype = result.prediction.output.mime_type
                result_extension = result.prediction.output.extensions[0] if len(
                    result.prediction.output.extensions
                ) > 0 else None
                result_charset = None
                if result.prediction.output.is_text:
                    stream_page = _read_charset_sample(file_stream)
                    result_charset = charset_normalizer.from_bytes(stream_page).best().encoding

                compatible = True
                if (
                    base_guess.mimetype is not None
                    and base_guess.mimetype != result_mimetype
                ):
                    compatible = False

                if (
                    base_guess.extension is not None
                    and base_guess.extension.lstrip(".")
                    not in result_extension
                ):
                    compatible = False

                if (
                    base_guess.charset is not None
                    and self._normalize_charset(base_guess.charset) != self._normalize_charset(result_charset)
                ):
                    compatible = False

                if compatible:
                    guesses.append(
                        StreamInfo(
                            mimetype=result_mimetype,
                            extension=result_extension,
                            charset=result_charset,
                            filename=base_guess.filename,
                            local_path=base_guess.local_path,
                            url=base_guess.url,
                        )
                    )
                else:
                    guesses.append(enhanced_guess)
                    guesses.append(
                        StreamInfo(
                            mimetype=result_mimetype,
                            extension=result_extension,
                            charset=result_charset,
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
