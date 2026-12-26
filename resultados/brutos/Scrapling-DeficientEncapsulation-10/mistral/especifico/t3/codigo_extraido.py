class SitemapSpider(Spider):

    sitemap_urls = []
    sitemap_follow: Optional[LinkExtractor] = None
    sitemap_alternate_links: bool = False

    def rules(self) -> List[CrawlRule]:
        return []

    async def start_requests(self) -> AsyncGenerator[Request, None]:
        if self.sitemap_urls:
            for url in self.sitemap_urls:
                yield Request(url, callback=self._parse_sitemap)
            return

        raise RuntimeError("`SitemapSpider` needs `sitemap_urls` to be set.")

    async def parse(self, response: "Response") -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        raise NotImplementedError(f"{self.__class__.__name__} must implement parse() method")
        yield  # Make this a generator for type checkers

    def _robots_body(self, response: "Response") -> List[str]:
        try:
            text = response.body.decode(response.encoding, errors="replace")
            parser = Protego.parse(text.removeprefix("\N{BYTE ORDER MARK}"))
        except Exception as e:
            self.logger.warning(f"Failed to parse robots.txt: {e}")
            return []
        return list(parser.sitemaps)

    def _extract_urls(self, root: Any) -> List[str]:
        urls: List[str] = []
        for url_el in root:
            if self._get_type(url_el) != "url":
                continue

            for child in url_el:
                name = self._get_type(child)
                if name == "loc" and child.text:
                    urls.append(child.text.strip())
                elif self.sitemap_alternate_links and name == "link":
                    href = child.get("href")
                    if href:
                        urls.append(href.strip())
        return urls

    @staticmethod
    def _get_type(el: Any) -> str:
        if not isinstance(el.tag, str):
            return ""
        return etree.QName(el.tag).localname

    def _sm_body(self, body: bytes, content_type: Optional[str] = None) -> SitemapResult:
        def _decompress(data: bytes, content_type: Optional[str] = None) -> bytes:
            try:
                return zlib.decompress(data)
            except OSError as e:
                self.logger.warning(f"Failed to decompress sitemap: {e}")
                return data

        try:
            body = _decompress(body, content_type)
        except OSError as e:
            self.logger.warning(f"Failed to decompress sitemap: {e}")
            return SitemapResult()

        try:
            root = etree.fromstring(body)
        except etree.XMLSyntaxError as e:
            self.logger.warning(f"Failed to parse sitemap XML: {e}")
            return SitemapResult()

        root_name = self._get_type(root)
        if root_name == "sitemapindex":
            locs = []
            for sm_el in root:
                if self._get_type(sm_el) == "sitemap":
                    for child in sm_el:
                        if self._get_type(child) == "loc" and child.text:
                            locs.append(child.text.strip())
                            break
            return SitemapResult(sitemaps=locs)
        if root_name == "urlset":
            return SitemapResult(urls=self._extract_urls(root))

        self.logger.warning(f"Unknown sitemap root element: {root_name!r}")
        return SitemapResult()

    async def _parse_sitemap(self, response: "Response") -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        if urlsplit(response.url).path.endswith("/robots.txt"):
            sitemaps = self._robots_body(response)
            if not sitemaps:
                self.logger.warning(f"No Sitemaps found in {response.url}")

            for sitemap_url in sitemaps:
                yield response.follow(sitemap_url, callback=self._parse_sitemap)
            return

        content_type = response.headers.get("content-type") if response.headers else None
        result = self._sm_body(response.body, content_type=content_type)

        def _follow_sitemaps(sitemap_url: str, callback: Callable[[Request], AsyncGenerator[Union[Dict[str, Any], Request, None], None]]):
            yield response.follow(sitemap_url, callback=callback)

        async def _descend_sitemaps(sitemaps: List[str], follow: Optional[LinkExtractor] = None) -> AsyncGenerator[Request, None]:
            for sitemap_url in sitemaps:
                if follow is not None and not follow.matches(sitemap_url):
                    continue
                yield response.follow(sitemap_url, callback=self._parse_sitemap)

        async def _dispatch_urls(urls: List[str], rules: List[CrawlRule]) -> AsyncGenerator[Request, None]:
            for url in urls:
                req = self._dispatch(response, url, rules)
                if req is not None:
                    yield req

        await _descend_sitemaps(result.sitemaps, self.sitemap_follow)
        await _dispatch_urls(result.urls, self.rules())
