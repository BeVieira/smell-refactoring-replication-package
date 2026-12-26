    from typing import Dict, Any, Optional, Iterable
    import exifread

    class StreamInfo:
        pass

    class DocumentConverterResult:
        def __init__(self, markdown: str):
            self.markdown = markdown.strip()

    def exiftool_metadata(file_stream: BinaryIO, exiftool_path: Optional[str] = None) -> Dict[str, str]:
        if exiftool_path is None:
            exiftool_path = "exiftool"
        metadata = {}
        with open(exiftool_path, "r", encoding="utf-8") as exif_cmd:
            exif_cmd.write(f"{file_stream.name} -m -s -P -G0 -j -k -T{'\n'.join(('%s:', '%s') for key in metadata.keys())}\n")
            for line in exif_cmd.readlines():
                key, value = line.strip().split(":")
                metadata[key] = value
        return metadata

    def get_exif_metadata(file_stream: BinaryIO, stream_info: StreamInfo, **kwargs: Dict[str, Any]) -> Iterable[str]:
        metadata = exiftool_metadata(file_stream, exiftool_path=kwargs.get("exiftool_path"))
        if metadata:
            for f in metadata:
                yield f"{f}: {metadata[f]}"

    def determine_audio_format(stream_info: StreamInfo) -> Optional[str]:
            audio_formats = {
                ".wav": "wav",
                ".mp3": "mp3",
                ".mp4": "mp4",
                ".m4a": "mp4",
            }
            return audio_formats.get(stream_info.extension, None)

    def convert(
            self,
            file_stream: BinaryIO,
            stream_info: StreamInfo,
            **kwargs: Dict[str, Any],
        ) -> DocumentConverterResult:
            md_content = ""
            metadata = get_exif_metadata(file_stream, stream_info, **kwargs)
            md_content += "\n".join(metadata)

            audio_format = determine_audio_format(stream_info)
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

            return DocumentConverterResult(markdown=md_content)
