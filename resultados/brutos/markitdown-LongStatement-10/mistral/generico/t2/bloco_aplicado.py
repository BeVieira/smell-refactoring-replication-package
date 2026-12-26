    class StreamInfo:
        def __init__(self, *, image_format: str, image_name: str):
            self.image_format = image_format
            self.image_name = image_name

        def __repr__(self):
            return f"StreamInfo(image_format={self.image_format}, image_name={self.image_name})"

        def _image_to_html_template(self) -> str:
            return f"<img src='data:{self.image_format};base64,{base64.b64encode(self.image_name).decode()}' alt='{escape_html(self.image_name)}' />"

        def _image_to_html(
            self, image_stream: BinaryIO, **kwargs: Any
        ) -> Optional[str]:
            image_name = self.image_name
            return None if not self._image_to_html_template() else self._image_to_html_template()

        def escape_html(text: str) -> str:
            return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
