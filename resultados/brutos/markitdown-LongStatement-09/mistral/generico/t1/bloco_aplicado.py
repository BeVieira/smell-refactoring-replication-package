    from pathlib import Path
    from typing import Optional

    def _get_image_info(self, shape):
        def _find_image_or_svg_blip(part):
            try:
                return part.image
            except Exception:
                return part

        try:
            image = _find_image_or_svg_blip(shape)
            return image.blob, image.content_type, image.filename
        except Exception:
            pass

        svg_blip = _find_image_or_svg_blip(self._find_svg_blip_part(shape))
        if svg_blip is not None:
            filename = Path(getattr(svg_blip, "partname", "") or "").name
            return svg_blip.blob, "image/svg+xml", filename

        return None, None, None
