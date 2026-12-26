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

        if self._accepts_by_mimetype(stream_info) or self._accepts_by_filename(stream_info):
            return True

        return False

    def _accepts_by_mimetype(self, stream_info: StreamInfo) -> bool:
        return stream_info.mimetype in ["text/plain", "text/html"]

    def _accepts_by_filename(self, stream_info: StreamInfo) -> bool:
        return stream_info.filename.endswith(".txt")
