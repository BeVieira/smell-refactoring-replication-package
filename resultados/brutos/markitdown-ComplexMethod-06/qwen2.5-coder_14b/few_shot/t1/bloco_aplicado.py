    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,  # Options to pass to the converter
    ) -> DocumentConverterResult:
        md_content = self._add_metadata(file_stream, kwargs)
        audio_format = self._determine_audio_format(stream_info)
        language = kwargs.get("language", "en-US")

        if audio_format:
            transcript = self._transcribe_audio(file_stream, audio_format, language)
            if transcript:
                md_content += "\n\n### Audio Transcript:\n" + transcript

        return DocumentConverterResult(markdown=md_content.strip())

    def _add_metadata(self, file_stream: BinaryIO, kwargs: Any) -> str:
        metadata = exiftool_metadata(
            file_stream, exiftool_path=kwargs.get("exiftool_path")
        )
        md_content = ""
        if metadata:
            for f in [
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
                if f in metadata:
                    md_content += f"{f}: {metadata[f]}\n"
        return md_content

    def _determine_audio_format(self, stream_info: StreamInfo) -> Optional[str]:
        if stream_info.extension == ".wav" or stream_info.mimetype == "audio/x-wav":
            return "wav"
        elif stream_info.extension == ".mp3" or stream_info.mimetype == "audio/mpeg":
            return "mp3"
        elif (
            stream_info.extension in [".mp4", ".m4a"]
            or stream_info.mimetype == "video/mp4"
        ):
            return "mp4"
        return None

    def _transcribe_audio(
        self, file_stream: BinaryIO, audio_format: str, language: str
    ) -> Optional[str]:
        try:
            return transcribe_audio(
                file_stream, audio_format=audio_format, language=language
            )
        except MissingDependencyException:
            return None
