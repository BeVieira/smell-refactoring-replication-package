    def accepts(self, file_stream: BinaryIO, stream_info: StreamInfo, **kwargs: Any) -> bool:
        """
        Return a quick determination on if the converter should attempt converting the document.

        Parameters:
        - file_stream: The file-like object to convert. Must support seek(), tell(), and read() methods.
        - stream_info: The StreamInfo object containing metadata about the file (mimetype, extension, charset, etc.)
        - kwargs: Additional keyword arguments for the converter.

        Returns:
        - bool: True if the converter can handle the document, False otherwise.
        """

        # Extract mimetype and extension from stream_info
        mimetype = stream_info.mimetype
        extension = stream_info.extension

        # Check mimetype and extension using helper functions
        return is_valid_mimetype(mimetype) or is_valid_extension(extension)

def is_valid_mimetype(mimetype: str) -> bool:
    return mimetype in ["text/plain", "text/csv", "application/json"]

def is_valid_extension(extension: str) -> bool:
    return extension in [".txt", ".csv", ".json"]
