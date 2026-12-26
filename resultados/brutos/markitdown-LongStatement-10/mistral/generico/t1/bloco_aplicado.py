    class StreamInfo:
        def __init__(self, *, image_format: str, image_name: str):
            self.image_format = image_format
            self.image_name = image_name

        def __repr__(self):
            return f"StreamInfo(image_format={self.image_format}, image_name={self.image_name})"

    def _image_to_html(
        image_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,
    ) -> Optional[str]:
        image_format, image_name = stream_info.image_format, stream_info.image_name

        def escape_html(text: str) -> str:
            return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

        html_template = f"""
        <img src="data:{image_format};base64,{base64.b64encode(image_stream.read()).decode()}"
        alt="{escape_html(image_name)}" />
        """

        return None if not html_template else html_template
