    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,
    ) -> bool:
        cur_pos = file_stream.tell()
        try:
            # Read operations advance the position
            data = file_stream.read(100)
            # ... peek at the first 100 bytes, etc.

            # Check if the converter should attempt converting the document
            # based on `stream_info` (typically, `stream_info.mimetype`, `stream_info.extension`).
            # In cases where the data is retrieved via HTTP, the `stream_info.url` might also be referenced to
            # make a determination (e.g., special converters for Wikipedia, YouTube etc).
            # Finally, it is conceivable that the `stream_info.filename` might be used in cases
            # where the filename is well-known (e.g., `Dockerfile`, `Makefile`, etc)

            # Reset the position to the original position
            file_stream.seek(cur_pos)

            # Raise an error if the subclass has not implemented the accepts() method
            if not self.can_handle_document():
                raise NotImplementedError(
                    f"The subclass, {type(self).__name__}, must implement the accepts() method to determine if they can handle the document."
                )

            return True
        except Exception as e:
            # Handle any exceptions that might occur during the read operation
            file_stream.seek(cur_pos)
            raise e

    def can_handle_document(self) -> bool:
        # Check if the subclass can handle the document
        return True
