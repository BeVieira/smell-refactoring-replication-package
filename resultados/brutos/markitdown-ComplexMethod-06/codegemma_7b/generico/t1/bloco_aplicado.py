    from typing import BinaryIO, Any

    class DocumentConverterResult:
        def __init__(self, markdown: str):
            self.markdown = markdown

    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,  # Options to pass to the converter
    ) -> DocumentConverterResult:
        md_content = exiftool_metadata(
            file_stream, exiftool_path=kwargs.get("exiftool_path")
        )

        audio_format = get_audio_format(stream_info)
        language = kwargs.get("language", "en-US")

        transcript = transcribe_audio(
            file_stream, audio_format=audio_format, language=language
        )

        return DocumentConverterResult(markdown=md_content + transcript)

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

    def transcribe_audio(
        file_stream: BinaryIO, audio_format: str, language: str
    ) -> str:
        try:
            return transcribe_audio(
                file_stream, audio_format=audio_format, language=language
            )
        except MissingDependencyException:
            return ""
