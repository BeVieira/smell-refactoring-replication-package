    def accepts(self, file_stream: BinaryIO, stream_info: StreamInfo, **kwargs: Any) -> bool:
        """
        Determines if the converter can handle the document based on `stream_info`.

        Args:
            file_stream: The file-like object to convert.
            stream_info: The StreamInfo object containing metadata about the file.
            kwargs: Additional keyword arguments for the converter.

        Returns:
            True if the converter can handle the document, False otherwise.
        """

        # Check mimetype and extension
        if stream_info.mimetype in ["text/plain", "text/html"]:
            return True

        # Check filename
        if stream_info.filename.endswith(".txt"):
            return True

        # Otherwise, cannot handle the document
        return False
