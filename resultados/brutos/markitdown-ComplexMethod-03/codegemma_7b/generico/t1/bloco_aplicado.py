    def _convert(
        self, *, file_stream: BinaryIO, stream_info_guesses: List[StreamInfo], **kwargs
    ) -> DocumentConverterResult:
        """Converts a binary stream to a Markdown document."""

        # Create a copy of the page_converters list, sorted by priority.
        sorted_converters = sorted(self._converters, key=lambda x: x.priority)

        # Iterate through each stream info guess and converter.
        for stream_info in stream_info_guesses + [StreamInfo()]:
            for converter in sorted_converters:
                # Check if the converter accepts the file.
                if converter.accepts(file_stream, stream_info, **kwargs):
                    # Convert the file using the converter.
                    try:
                        result = converter.convert(file_stream, stream_info, **kwargs)
                    except Exception:
                        # Log the exception and continue to the next converter.
                        logging.exception(f"Error converting file with converter {converter}")
                        continue

                    # Normalize the content.
                    result.text_content = "\n".join(
                        [line.rstrip() for line in re.split(r"\r?\n", result.text_content)]
                    )
                    result.text_content = re.sub(r"\n{3,}", "\n\n", result.text_content)

                    # Return the result.
                    return result

        # If no converter could convert the file, raise an exception.
        raise UnsupportedFormatException(
            "Could not convert stream to Markdown. No converter attempted a conversion, suggesting that the filetype is simply not supported."
        )
