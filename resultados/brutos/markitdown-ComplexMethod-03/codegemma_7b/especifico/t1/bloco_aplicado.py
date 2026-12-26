    def _convert(
        self, *, file_stream: BinaryIO, stream_info_guesses: List[StreamInfo], **kwargs
    ) -> DocumentConverterResult:
        res: Union[None, DocumentConverterResult] = None

        # Create a copy of the page_converters list, sorted by priority.
        sorted_registrations = sorted(self._converters, key=lambda x: x.priority)

        # Remember the initial stream position so that we can return to it
        cur_pos = file_stream.tell()

        for stream_info in stream_info_guesses + [StreamInfo()]:
            for converter_registration in sorted_registrations:
                converter = converter_registration.converter

                # Check if the converter accepts the file
                if converter.accepts(file_stream, stream_info, **kwargs):
                    try:
                        # Perform the conversion
                        res = converter.convert(file_stream, stream_info, **kwargs)

                        # Normalize the content
                        if res is not None:
                            res.text_content = "\n".join(
                                [line.rstrip() for line in re.split(r"\r?\n", res.text_content)]
                            )
                            res.text_content = re.sub(r"\n{3,}", "\n\n", res.text_content)
                            return res
                    except Exception:
                        pass

        # If we get here, no converter worked
        raise UnsupportedFormatException(
            "Could not convert stream to Markdown. No converter attempted a conversion, suggesting that the filetype is simply not supported."
        )
