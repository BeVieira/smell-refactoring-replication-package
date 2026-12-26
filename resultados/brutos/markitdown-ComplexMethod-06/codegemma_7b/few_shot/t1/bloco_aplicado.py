    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,  # Options to pass to the converter
    ) -> DocumentConverterResult:
        md_content = exiftool_metadata_to_markdown(
            file_stream, exiftool_path=kwargs.get("exiftool_path")
        )

        audio_format = get_audio_format(stream_info)
        if audio_format:
            try:
                transcript = transcribe_audio(
                    file_stream, audio_format=audio_format, language=kwargs.get("language", "en-US")
                )
                if transcript:
                    md_content += "\n\n### Audio Transcript:\n" + transcript
            except MissingDependencyException:
                pass

        return DocumentConverterResult(markdown=md_content.strip())

    def exiftool_metadata_to_markdown(file_stream: BinaryIO, exiftool_path: str) -> str:
        metadata = exiftool_metadata(file_stream, exiftool_path=exiftool_path)
        if not metadata:
            return ""

        md_content = ""
        for field in [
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
            if field in metadata:
                md_content += f"{field}: {metadata[field]}\n"

        return md_content.strip()

    def get_audio_format(stream_info: StreamInfo) -> str:
        if stream_info.extension == ".wav" or stream_info.mimetype == "audio/x-wav":
            return "wav"
        elif stream_info.extension == ".mp3" or stream_info.mimetype == "audio/mpeg":
            return "mp3"
        elif (
            stream_info.extension in [".mp4", ".m4a"]
            or stream_info.mimetype == "video/mp4"
        ):
            return "mp4"
        else:
            return None
