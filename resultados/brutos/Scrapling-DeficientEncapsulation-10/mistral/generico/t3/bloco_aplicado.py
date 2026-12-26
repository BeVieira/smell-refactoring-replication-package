from typing import List, Optional, Union
import etree
from scrapy.linkextractors import LinkExtractor
from scrapy.spiders import Spider
from scrapy.http import Request, Response
from scrapy.utils.response import urlsplit
from scrapy.utils.python import to_bytes
from scrapy.utils.xml.protego import Protego
from scrapy.exceptions import NotImplementedError
from scrapy.crawler import CrawlerProcess, CrawlRequest, CrawlSpider
from scrapy.selector import Selector
from scrapy.utils.request import request_fingerprint
from scrapy.utils.misc import get_as_bytes
from scrapy.http._responses import SitemapResult

class SitemapSpider(CrawlSpider):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._sitemap_urls = self._sitemap_urls or []
        self._sitemap_follow = self._sitemap_follow or LinkExtractor()
        self._sitemap_alternate_links = self._sitemap_alternate_links or False
        self._sitemap_extractor = self._SitemapExtractor()

    async def start_requests(self):
        if not self._sitemap_urls:
            raise RuntimeError("`SitemapSpider` needs `_sitemap_urls` to be set.")
        for url in self._sitemap_urls:
            yield CrawlRequest(url, callback=self._parse_sitemap)

    async def parse(self, response: Response):
        """Default callback for processing responses"""
        raise NotImplementedError(f"{self.__class__.__name__} must implement parse() method")

    def _get_sitemaps_from_robots(self, response: Response) -> List[str]:
        try:
            text = response.body.decode(response.encoding, errors="replace")
            parser = Protego.parse(text.removeprefix("\N{BYTE ORDER MARK}"))
        except Exception as e:
            self.logger.warning(f"Failed to parse robots.txt: {e}")
            return []
        return list(parser.sitemaps)

    def _extract_urls(self, root: etree._Element) -> List[str]:
        return self._sitemap_extractor.extract_urls(root)

    class _SitemapExtractor:
        def __init__(self):
            self._url_extractor = self._UrlExtractor()

        def extract_urls(self, root: etree._Element) -> List[str]:
            return self._url_extractor.extract_urls(root)

        class _UrlExtractor:
            def extract_urls(self, root: etree._Element) -> List[str]:
                urls: List[str] = []
                for url_el in root:
                    if self._get_type(url_el) != "url":
                        continue

                    for child in url_el:
                        name = self._get_type(child)
                        if name == "loc" and child.text:
                            urls.append(child.text.strip())
                        elif self._sitemap_alternate_links and name == "link":
                            href = child.get("href")
                            if href:
                                urls.append(href.strip())
                return urls

            @staticmethod
            def _get_type(el: etree._Element) -> str:
                if not isinstance(el.tag, str):
                    return ""
                return etree.QName(el.tag).localname

    def _parse_sitemap(self, response: Response):
        if urlsplit(response.url).path.endswith("/robots.txt"):
            sitemaps = self._get_sitemaps_from_robots(response)
            if not sitemaps:
                self.logger.warning(f"No Sitemaps found in {response.url}")

            for sitemap_url in sitemaps:
                yield CrawlRequest(sitemap_url, callback=self._parse_sitemap)
        else:
            content_type = response.headers.get("content-type") if response.headers else None
            result = self._parse_sitemap_xml(response, content_type)

            for child_url in result.sitemaps:
                if not self._sitemap_follow.matches(child_url):
                    continue
                yield CrawlRequest(child_url, callback=self._parse_sitemap)

            rules = self.rules
            for url in result.urls:
                req = self._dispatch(response, url, rules)
                if req is not None:
                    yield req

    def _parse_sitemap_xml(self, response: Response, content_type: Optional[str] = None) -> SitemapResult:
        content_type = content_type or response.headers.get("content-type")
        body = to_bytes(response.body) if not content_type else get_as_bytes(response.body, content_type)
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
            return SitemapResult(urls=self._sitemap_extractor.extract_urls(root))

        self.logger.warning(f"Unknown sitemap root element: {root_name!r}")
        return SitemapResult()
