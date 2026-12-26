from typing import Union, Callable, Iterable, Tuple, List, Set
import re
from urllib.parse import urlsplit, urljoin, canonicalize, urlencode
from collections import ChainMap
from re import Pattern, PatternInput, error

class LinkExtractor:
    def __init__(
        self,
        allow: Union[str, Pattern, PatternInput] = (),
        deny: Union[str, Pattern, PatternInput] = (),
        allow_domains: Iterable[str] = (),
        deny_domains: Iterable[str] = (),
        restrict_css: Iterable[str] = (),
        restrict_xpath: Iterable[str] = (),
        tags: Iterable[str] = ("a", "area"),
        attrs: Iterable[str] = ("href",),
        canonicalize: bool = True,
        strip: bool = True,
        keep_fragment: bool = False,
        deny_extensions: Optional[Iterable[str]] = None,
        process: Callable[[str], str] | None = None,
    ):
        self.allow_patterns = self._compile_patterns(allow)
        self.deny_patterns = self._compile_patterns(deny)
        self.allow_domains = self._to_str_tuple(allow_domains)
        self.deny_domains = self._to_str_tuple(deny_domains)
        self.restrict_css = self._to_str_tuple(restrict_css)
        self.restrict_xpath = self._to_str_tuple(restrict_xpath)
        self.tags = tuple(tags)
        self.attrs = tuple(attrs)
        self.canonicalize = canonicalize
        self.strip = strip
        self.keep_fragment = keep_fragment
        self.deny_extensions = set(
            (ext.lower().lstrip(".") for ext in deny_extensions) if deny_extensions is not None else IGNORED_EXTENSIONS
        )
        self.process = process if callable(process) else self._filler

    def _compile_patterns(self, patterns: Union[str, PatternInput]) -> Tuple[Pattern[str], ...]:
        if isinstance(patterns, str):
            return (re.compile(patterns),)
        return tuple(re.compile(p) for p in patterns)

    def _to_str_tuple(self, items: Iterable[Union[str, Iterable[str]]]) -> Tuple[str, ...]:
        return tuple(chain.from_iterable(items))

    def extract(self, response: "Response") -> List[str]:
        """Return absolute, filtered, deduped URLs from `response`."""
        scopes: List[Any] = []
        if self.restrict_xpath:
            scopes.extend(response.xpath(self._xpath_search_selector()))
        if self.restrict_css:
            scopes.extend(response.css(self._css_search_selector()))
        scopes = [response] if not self.restrict_xpath and not self.restrict_css else scopes

        out: List[str] = []
        for scope in scopes:
            for url in self._extract_links(scope):
                if url:
                    out.append(self._process_url(url))

        return list(dict.fromkeys(out))

    def _xpath_search_selector(self) -> str:
        return "| ".join([f"descendant-or-self::{tag}/@{attr}" for tag in self.tags for attr in self.attrs])

    def _css_search_selector(self) -> str:
        return "| ".join([f"*{tag}[{attr}]" for tag in self.tags for attr in self.attrs])

    def _extract_links(self, scope: Any) -> Iterable[Any]:
        for url in scope.xpath("//a/@href | //area/@href"):
            yield url

    def _process_url(self, url: str) -> str:
        if self.strip:
            url = strip_html5_whitespace(url)
            if not url:
                return ""
        try:
            url = urljoin(str(scope.url), url)
        except error:
            return ""
        url = self.process(url)
        if not url:
            return ""

        try:
            if self.canonicalize:
                url = canonicalize_url(url, keep_fragments=self.keep_fragment)
            url = safe_url_string(url, encoding=scope.encoding)
        except error:
            return ""

        return self._url_passes(url)

    def matches(self, url: str) -> bool:
        """URL-only filter (no response extraction).

        Applies allow/deny/allow_domains/deny_domains/deny_extensions to a single URL.
        Used by `SitemapSpider` to dispatch sitemap URLs through `CrawlRule`s without
        needing a `Response`.
        """
        if self.canonicalize:
            url = canonicalize_url(url, keep_fragments=self.keep_fragment)
        return self._url_passes(url)

    def _url_passes(self, url: str) -> bool:
        if url.split("://", 1)[0] not in valid_schemas:
            return False

        if self.deny_extensions and any(ext in self.deny_extensions for ext in _url_extensions(url)):
            return False

        if self.allow and not any(p.search(url) for p in self.allow_patterns):
            return False
        if self.deny and any(p.search(url) for p in self.deny_patterns):
            return False

        if self.allow_domains or self.deny_domains:
            host = (urlsplit(url).hostname or "").lower()
            if self.allow_domains and not any(host == d or host.endswith("." + d) for d in self.allow_domains):
                return False
            if self.deny_domains and any(host == d or host.endswith("." + d) for d in self.deny_domains):
                return False
        return True
