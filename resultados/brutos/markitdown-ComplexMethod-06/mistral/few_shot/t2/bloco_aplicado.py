    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,
    ) -> DocumentConverterResult:
        md_content = ""

        def get_metadata(file_stream, exiftool_path):
            metadata = exiftool_metadata(file_stream, exiftool_path)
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
                    # "Duration", -- Wrong values when read from memory
                    "NumChannels",
                    "SampleRate",
                    "AvgBytesPerSec",
                    "BitsPerSample",
                ]:
                    if f in metadata:
                        md_content += f"{f}: {metadata[f]}\n"
            return metadata

        def get_audio_format(stream_info):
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

        def get_audio_language(kwargs):
            return kwargs.get("language", "en-US")

        metadata = get_metadata(file_stream, kwargs.get("exiftool_path"))
        audio_format = get_audio_format(stream_info)
        language = get_audio_language(kwargs)

        if audio_format:
            try:
                transcript = transcribe_audio(
                    file_stream, audio_format=audio_format, language=language
                )
                if transcript:
                    md_content += "\n\n### Audio Transcript:\n" + transcript
            except MissingDependencyException:
                pass

        return DocumentConverterResult(markdown=md_content.strip())
