    class ImageRenderer:
        def _image_to_html(
            self,
            image_stream: BinaryIO,
            stream_info: StreamInfo,
            **kwargs: Any,
        ) -> Optional[str]:
            """Override to render an embedded image as an HTML fragment.

            The stream is borrowed, seekable, and positioned at zero; do not close
            or retain it. StreamInfo describes the image, not the workbook. Existing
            conversion options are forwarded through kwargs.

            Return None or blank text to retain the native representation (no image
            output). Otherwise return HTML, escaping any literal text. Images appear
            after their sheet's table, in the existing worksheet image order. Linked
            images are not fetched. Hook failures propagate through the normal
            conversion failure path.
            """
            return None
