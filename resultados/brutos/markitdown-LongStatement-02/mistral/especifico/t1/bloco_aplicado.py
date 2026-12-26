    def _get_mimetype(stream_info):
        return stream_info.mimetype

    def _get_extension(stream_info):
        return stream_info.extension

    def accepts(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,
    ):
        mimetype = _get_mimetype(stream_info)
        extension = _get_extension(stream_info)

        # Your custom logic here, if needed

        cur_pos = file_stream.tell()
        if cur_pos != file_stream.seek(0, 2):
            file_stream.seek(cur_pos)

        return bool(mimetype) or bool(extension)
