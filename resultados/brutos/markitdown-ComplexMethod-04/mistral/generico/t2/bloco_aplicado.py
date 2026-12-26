    from typing import List, Optional
    import mimetypes
    import io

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
            return type(self)(
                mimetype=self.mimetype if "mimetype" not in kwargs else kwargs["mimetype"],
                extension=self.extension if "extension" not in kwargs else kwargs["extension"],
                charset=self.charset if "charset" not in kwargs else kwargs["charset"],
                filename=self.filename if "filename" not in kwargs else kwargs["filename"],
                local_path=self.local_path if "local_path" not in kwargs else kwargs["local_path"],
                url=self.url if "url" not in kwargs else kwargs["url"],
            )

        @staticmethod
        def _get_mimetype_from_extension(extension):
            _, mimetype = mimetypes.guess_type("placeholder" + extension, strict=False)
            return mimetype

        @staticmethod
        def _get_extension_from_mimetype(mimetype):
            extensions = mimetypes.guess_all_extensions(mimetype, strict=False)
            return extensions[0] if len(extensions) > 0 else None

    def _get_stream_info_guesses(
        self, file_stream: io.BinaryIO, base_guess: StreamInfo
    ) -> List[StreamInfo]:
        guesses = []

        enhanced_guess = base_guess.copy_and_update()

        if base_guess.mimetype is None:
            enhanced_guess.mimetype = StreamInfo._get_mimetype_from_extension(base_guess.extension)

        if base_guess.extension is None:
            enhanced_guess.extension = StreamInfo._get_extension_from_mimetype(base_guess.mimetype)

        # ... (rest of the code remains the same)
