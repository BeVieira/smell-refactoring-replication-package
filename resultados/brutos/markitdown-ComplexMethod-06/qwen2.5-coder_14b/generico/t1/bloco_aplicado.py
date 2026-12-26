    from typing import Any, BinaryIO, Dict, Optional

    def extract_metadata(file_stream: BinaryIO, exiftool_path: Optional[str] = None) -> Dict[str, Any]:
        metadata = exiftool_metadata(file_stream, exiftool_path=exiftool_path)
        return {key: value for key, value in metadata.items() if key in [
            "Title", "Artist", "Author", "Band", "Album", "Genre", "Track",
            "DateTimeOriginal", "CreateDate", "NumChannels", "SampleRate",
            "AvgBytesPerSec", "BitsPerSample"
        ]}

    def determine_audio_format(stream_info: StreamInfo) -> Optional[str]:
        if stream_info.extension == ".wav" or stream_info.mimetype == "audio/x-wav":
            return "wav"
        elif stream_info.extension == ".mp3" or stream_info.mimetype == "audio/mpeg":
            return "mp3"
        elif stream_info.extension in [".mp4", ".m4a"] or stream_info.mimetype == "video/mp4":
            return "mp4"
        return None

    def format_metadata(metadata: Dict[str, Any]) -> str:
        return "\n".join(f"{key}: {value}" for key, value in metadata.items())

    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,  # Options to pass to the converter
    ) -> DocumentConverterResult:
        md_content = ""

        # Add metadata
        metadata = extract_metadata(file_stream, exiftool_path=kwargs.get("exiftool_path"))
        if metadata:
            md_content += format_metadata(metadata)

        # Figure out the audio format for transcription
        audio_format = determine_audio_format(stream_info)

        # Figure out the audio language for transcription, default to "en-US"
        language = kwargs.get("language", "en-US")

        # Transcribe
        if audio_format:
            try:
                transcript = transcribe_audio(
                    file_stream, audio_format=audio_format, language=language
                )
                if transcript:
                    md_content += "\n\n### Audio Transcript:\n" + transcript
            except MissingDependencyException:
                pass

        # Return the result
        return DocumentConverterResult(markdown=md_content.strip())
