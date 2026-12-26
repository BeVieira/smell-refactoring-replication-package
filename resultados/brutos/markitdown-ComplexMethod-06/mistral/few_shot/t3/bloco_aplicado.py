    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,
    ):
        md_content = ""

        def _get_metadata(file_stream, exiftool_path):
            metadata = exiftool_metadata(file_stream, exiftool_path)
            return metadata if metadata else {}

        def _get_audio_format(stream_info):
            formats = {
                ".wav": "wav",
                ".mp3": "mp3",
                ".mp4": "mp4",
                ".m4a": "mp4",
            }
            return formats.get(stream_info.extension, None) if stream_info.extension else None

        def _get_audio_language(kwargs):
            return kwargs.get("language", "en-US")

        metadata = _get_metadata(file_stream, kwargs.get("exiftool_path"))
        audio_format = _get_audio_format(stream_info)
        language = _get_audio_language(kwargs)

        if audio_format:
            try:
                transcript = transcribe_audio(
                    file_stream, audio_format=audio_format, language=language
                )
                if transcript:
                    md_content += "\n\n### Audio Transcript:\n" + transcript
            except MissingDependencyException:
                pass

        for key in [
            "Title",
            "Artist",
            "Author",
            "Band",
            "Album",
            "Genre",
            "Track",
            "DateTimeOriginal",
            "CreateDate",
            "NumChannels",
            "SampleRate",
            "AvgBytesPerSec",
            "BitsPerSample",
        ]:
            if key in metadata:
                md_content += f"{key}: {metadata[key]}\n"

        return DocumentConverterResult(markdown=md_content.strip())
