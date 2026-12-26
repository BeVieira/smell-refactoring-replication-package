    def _get_image_info(self, shape):
        try:
            return shape.image.blob, shape.image.content_type, shape.image.filename
        except ValueError as e:
            if "no embedded image" in str(e):
                part = self._find_svg_blip_part(shape)
                if part is not None:
                    return part.blob, "image/svg+xml", os.path.basename(getattr(part, "partname", "") or "") or None
        return None, None, None
