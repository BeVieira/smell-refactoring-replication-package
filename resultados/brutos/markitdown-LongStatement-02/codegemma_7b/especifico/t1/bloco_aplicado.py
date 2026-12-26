    def accepts(self, file_stream: BinaryIO, stream_info: StreamInfo, **kwargs: Any) -> bool:
        """
        Return a quick determination on if the converter should attempt converting the document.
        """

        # Extract relevant information from stream_info
        mimetype = stream_info.mimetype
        extension = stream_info.extension

        # Determine if the converter can handle the document based on mimetype and extension
        if mimetype in ["text/plain", "application/json"]:
            return True
        elif extension in [".csv", ".xml"]:
            return True
        else:
            return False
