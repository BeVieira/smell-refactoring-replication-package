    def _get_image_info(self, shape):
        image = None
        filename = None
        content_type = None

        try:
            image = shape.image
            content_type = image.content_type
            filename = image.filename
        except Exception:
            pass

        if image is None:
            part = self._find_svg_blip_part(shape)
            if part is not None:
                try:
                    partname = getattr(part, "partname", "") or ""
                    filename = os.path.basename(partname)
                    content_type = "image/svg+xml"
                except Exception:
                    pass

        return image.blob if image else None, content_type, filename
