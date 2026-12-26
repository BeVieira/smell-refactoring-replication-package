    def accepts(self, file_stream: BinaryIO, stream_info: StreamInfo, **kwargs: Any) -> bool:
        max_length = 120
        chunk_size = 100

        def _check_and_seek(operation):
            cur_pos = file_stream.tell()
            try:
                operation()
            except Exception as e:
                file_stream.seek(cur_pos)
                raise e

        def _determine_acceptance_chunked():
            if not self.can_handle_document():
                raise NotImplementedError(
                    f"The subclass, {type(self).__name__}, must implement the accepts() method to determine if they can handle the document."
                )
            return True

        _check_and_seek(lambda: file_stream.seek(chunk_size, 1))
        data = file_stream.read(chunk_size)

        def _determine_acceptance():
            return _determine_acceptance_chunked() if len(_determine_acceptance_chunked.__code__.co_code) > max_length else _determine_acceptance_chunked

        return _determine_acceptance()

    def chunk_chunk(func):
        def _chunked_func(*args, **kwargs):
            chunks = []
            for i in range(0, len(func.__code__.co_code), max_length):
                chunks.append(func.__code__.co_code[i:i + max_length])
            return compile(''.join(chunks), '<string>', 'exec')(func, func.__globals__)
        return _chunked_func

    def can_handle_document(self) -> bool:
        # Check if the subclass can handle the document
        return True
