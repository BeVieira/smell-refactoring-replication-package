    def _get_image_info(self, shape):
        def _find_image_or_svg_blip(part):
            try:
                return part.blob, part.content_type, getattr(part, "partname", "") or None
            except Exception:
                pass

        try:
            image = shape.image
            return image.blob, image.content_type, image.filename
        except Exception:
            pass

        part = _find_svg_blip_part(shape)
        if part is not None:
            return _find_image_or_svg_blip(part)

        return None, None, None
