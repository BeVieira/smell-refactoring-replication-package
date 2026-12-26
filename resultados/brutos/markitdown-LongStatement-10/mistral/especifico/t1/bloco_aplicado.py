    def _image_to_html(
            self,
            image_stream: BinaryIO,
            stream_info: StreamInfo,
            **kwargs: Any,
        ) -> Optional[str]:
            borrowed_stream = image_stream
            seekable_stream = borrowed_stream
            positioned_at_zero = seekable_stream.seekable() and seekable_stream.tell() == 0

            if not positioned_at_zero:
                borrowed_stream.seek(0)

            description = (
                "Override to render an embedded image as an HTML fragment.\n\n"
                "The stream is borrowed, seekable, and positioned at zero; do not close\n"
                "or retain it. StreamInfo describes the image, not the workbook. Existing\n"
                "conversion options are forwarded through kwargs.\n\n"
                "Return None or blank text to retain the native representation (no image\n"
                "output). Otherwise return HTML, escaping any literal text. Images appear\n"
                "after their sheet's table, in the existing worksheet image order. Linked\n"
                "images are not fetched. Hook failures propagate through the normal\n"
                "conversion failure path.\n"
            )

            if not positioned_at_zero:
                description += "\nThe stream is now positioned at zero."

            if not borrowed_stream:
                description += "\nThe image stream is empty."

            if not stream_info:
                description += "\nThe stream info is empty."

            if not kwargs:
                description += "\nNo conversion options are provided."

            if not positioned_at_zero or not borrowed_stream or not stream_info:
                return None

            if not kwargs:
                return description

            # Rest of the original code...
