    def _image_to_html(
        self,
        image_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,
    ) -> Optional[str]:
        html_fragment = ""
        if image_stream:
            html_fragment = f'<img src="data:image/{stream_info.mime_type};base64,{base64.b64encode(image_stream.read()).decode()}" />'
        return html_fragment
