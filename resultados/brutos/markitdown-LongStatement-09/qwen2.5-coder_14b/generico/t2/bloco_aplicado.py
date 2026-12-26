    def _get_image_info(self, shape):
        """Return (blob, content_type, filename) for a picture shape.

        Handles SVG images that lack a rasterized fallback. In that case
        ``shape.image`` raises ``ValueError("no embedded image")`` because the
        ``<a:blip>`` has no ``r:embed`` attribute (only an ``<asvg:svgBlip>``
        extension). We fall back to resolving the SVG blip directly.
        """
        try:
            image = shape.image
            return image.blob, image.content_type, image.filename
        except ValueError as e:
            if "no embedded image" in str(e):
                return self._handle_svg_blip(shape)
            raise

        return None, None, None

    def _handle_svg_blip(self, shape):
        part = self._find_svg_blip_part(shape)
        if part is not None:
            try:
                filename = self._get_filename_from_part(part)
                return part.blob, "image/svg+xml", filename
            except Exception:
                pass
        return None, None, None

    def _get_filename_from_part(self, part):
        partname = getattr(part, "partname", "") or ""
        return os.path.basename(partname) or None
