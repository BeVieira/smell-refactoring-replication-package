    def _get_metadata(metadata_keys, metadata):
        md_content = ""
        for f in metadata_keys:
            if f in metadata:
                md_content += f"{f}: {metadata[f]}\n"
        return md_content

    def _get_audio_format(stream_info):
        audio_formats = [
            ("wav", ".wav", "audio/x-wav"),
            ("mp3", ".mp3", "audio/mpeg"),
            ("mp4", [".mp4", ".m4a"], "video/mp4"),
        ]

        for format_info in audio_formats:
            if (
                stream_info.extension in format_info[1]
                or stream_info.mimetype == format_info[2]
            ):
                return format_info[0]
        return None

    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,
    ):
        md_content = ""

        metadata = _get_metadata(
            [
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
            ],
            exiftool_metadata(
                file_stream, exiftool_path=kwargs.get("exiftool_path")
            ),
        )
        if metadata:
            md_content += md_content

        audio_format = _get_audio_format(stream_info)

        language = kwargs.get("language", "en-US")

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
