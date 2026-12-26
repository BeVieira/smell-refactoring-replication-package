    def _get_image_info(self, shape):
        """Return (blob, content_type, filename) for a picture shape."""

        try:
            image = shape.image
            return image.blob, image.content_type, image.filename
        except Exception:
            pass

        part = self._find_svg_blip_part(shape)
        if part is not None:
            try:
                filename = os.path.basename(getattr(part, "partname", "") or "") or None
                return part.blob, "image/svg+xml", filename
            except Exception:
                pass

        return None, None, None
