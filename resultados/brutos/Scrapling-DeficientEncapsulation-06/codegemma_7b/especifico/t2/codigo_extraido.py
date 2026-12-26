class LinkExtractor:
    def _extract(self, root):
        out: List[str] = []
        search_selector = "| ".join([f"descendant-or-self::{tag}/@{attr}" for tag in self.tags for attr in self.attrs])
        for url in root.xpath(search_selector):
            if not url:
                continue
            url = str(url)
            if self.strip:
                url = strip_html5_whitespace(url)
                if not url:
                    continue
            try:
                url = str(response.urljoin(url))
            except ValueError:
                log.debug(f"Skipping the extraction of bad URL {url!r}")
                continue
            url = self.process(url)
            if not url:
                continue

            try:
                if self.canonicalize:
                    url = canonicalize_url(url, keep_fragments=self.keep_fragment)
                url = safe_url_string(url, encoding=response.encoding)
            except ValueError:
                log.debug(f"Skipping the extraction of bad URL {url!r}")
                continue

            if self._url_passes(url):
                out.append(url)

        return list(dict.fromkeys(out))
