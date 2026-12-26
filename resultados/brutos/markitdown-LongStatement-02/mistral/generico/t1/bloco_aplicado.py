    class AbstractConverter:
        def accepts(self, file_stream: BinaryIO, stream_info: StreamInfo, **kwargs: Any) -> bool:
            cur_pos = file_stream.tell()
            try:
                # Read and check the first 100 bytes, or less if EOF is reached
                data = file_stream.read(100)
                # Reset the position to the original position
                file_stream.seek(cur_pos)

                # Determine if the converter can handle the document
                # Based on `stream_info` (typically, `stream_info.mimetype`, `stream_info.extension`)
                # In cases where the data is retrieved via HTTP, the `stream_info.url` might also be referenced
                # to make a determination (e.g., special converters for Wikipedia, YouTube etc)
                # Finally, it is conceivable that the `stream_info.filename` might be used in cases
                # where the filename is well-known (e.g., `Dockerfile`, `Makefile`, etc)
                if self._determine_acceptance(data, stream_info):
                    return True
            except Exception:
                pass

            # Raise an error if the subclass has not implemented the accepts() method
            raise NotImplementedError(
                f"The subclass, {type(self).__name__}, must implement the accepts() method to determine if they can handle the document."
            )

        def _determine_acceptance(self, data: bytes, stream_info: StreamInfo) -> bool:
            # Implementation for determining if the converter can handle the document
            # Should be overridden by subclasses
            return False
