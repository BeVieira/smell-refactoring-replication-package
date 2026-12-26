class SitemapSpider(Spider):
    # ... (unchanged code)

    def _decompress(self, data: bytes, content_type: Optional[str] = None) -> bytes:
        """Decompresses sitemap data."""
        try:
            if content_type and "gzip" in content_type:
                return gzip.decompress(data)
            elif content_type and "deflate" in content_type:
                return zlib.decompress(data)
            else:
                return data
        except Exception as e:
            self.logger.warning(f"Failed to decompress sitemap: {e}")
            return b""
