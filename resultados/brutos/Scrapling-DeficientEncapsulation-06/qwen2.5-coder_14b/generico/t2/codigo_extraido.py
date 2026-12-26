from typing import Union, Tuple, Iterable, Optional, Callable, Any, Set
from urllib.parse import urlsplit
from re import Pattern, compile as re_compile
from scrapy.http import Response
from scrapy.utils.url import canonicalize_url, safe_url_string
from scrapy.utils.log import log
from scrapy.utils.misc import strip_html5_whitespace, valid_schemas, IGNORED_EXTENSIONS

class LinkExtractor:
    """Extracts and filters URLs from a `Response` (or a single URL via `matches`).

    All matching is regex-based; allow/deny patterns can be plain strings (compiled
    with `re.compile`) or pre-compiled `re.Pattern` objects, individually or as an
    iterable.

    :param allow: Regex pattern(s) URLs must match to be kept. String, compiled `re.Pattern`,
        or an iterable of either. Empty means match all.
    :param deny: Regex pattern(s) URLs must NOT match. Takes precedence over `allow`.
    :param allow_domains: Domain(s) to keep. Matches the exact host or any subdomain
        (e.g. `"example.com"` matches `"api.example.com"`). String or iterable.
    :param deny_domains: Domain(s) to exclude. Same matching rules as `allow_domains`.
    :param restrict_css: CSS selectors to scope DOM extraction to. Empty means whole page.
    :param restrict_xpath: XPath selectors to scope DOM extraction to. Empty means whole page.
    :param tags: Element tags to look for links in. Default ("a", "area").
    :param attrs: Attributes on those tags to read URLs from. Default ("href",).
    :param canonicalize: Canonicalize URLs (sort query params, normalize path). Default True.
    :param strip: Strip whitespace from extracted URLs. Default True.
    :param keep_fragment: Preserve the URL fragment when canonicalizing. Default False.
    :param deny_extensions: File extensions to drop. Default `IGNORED_EXTENSIONS`.
    :param process: A function to do a process on the values extracted before using them. Return None to drop any value.
    """

    def __init__(
        self,
        allow: Union[str, Pattern[str], Iterable[Union[str, Pattern[str]]]] = (),
        deny: Union[str, Pattern[str], Iterable[Union[str, Pattern[str]]]] = (),
        allow_domains: Union[str, Iterable[str]] = (),
        deny_domains: Union[str, Iterable[str]] = (),
        restrict_css: Union[str, Iterable[str]] = (),
        restrict_xpath: Union[str, Iterable[str]] = (),
        tags: Iterable[str] = ("a", "area"),
        attrs: Iterable[str] = ("href",),
        canonicalize: bool = True,
        strip: bool = True,
        keep_fragment: bool = False,
        deny_extensions: Optional[Iterable[str]] = None,
        process: Optional[Callable[[Any], Any]] = None,
    ) -> None:
        self.allow: Tuple[Pattern[str], ...] = self._compile_patterns(allow)
        self.deny: Tuple[Pattern[str], ...] = self._compile_patterns(deny)
        self.allow_domains: Tuple[str, ...] = tuple(d.lower() for d in self._to_str_tuple(allow_domains))
        self.deny_domains: Tuple[str, ...] = tuple(d.lower() for d in self._to_str_tuple(deny_domains))
        self.restrict_css: Tuple[str, ...] = self._to_str_tuple(restrict_css)
        self.restrict_xpath: Tuple[str, ...] = self._to_str_tuple(restrict_xpath)
        self.tags: Tuple[str, ...] = tuple(tags)
        self.attrs: Tuple[str, ...] = tuple(attrs)
        self.canonicalize = canonicalize
        self.strip = strip
        self.keep_fragment = keep_fragment
        self.deny_extensions: Set[str] = set(
            (ext.lower().lstrip(".") for ext in deny_extensions) if deny_extensions is not None else IGNORED_EXTENSIONS
        )
        self.process: Callable[[Any], Any] = process if callable(process) else self._filler

    def extract(self, response: "Response") -> List[str]:
        """Return absolute, filtered, deduped URLs from `response`."""
        scopes: List[Any] = []
        if self.restrict_xpath:
            scopes.extend(response.xpath(xp) for xp in self.restrict_xpath)
        if self.restrict_css:
            scopes.extend(response.css(cs) for cs in self.restrict_css)
        if not scopes:
            scopes = [response]

        out: List[str] = []
        search_selector = "| ".join(f"descendant-or-self::{tag}/@{attr}" for tag in self.tags for attr in self.attrs)
        for scope in scopes:
            for url in scope.xpath(search_selector):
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

                if not self._url_passes(url):
                    continue

                out.append(url)

        return list(dict.fromkeys(out))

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

        if self.deny_extensions and any(ext in self.deny_extensions for ext in self._url_extensions(url)):
            return False

        if self.allow and not any(p.search(url) for p in self.allow):
            return False
        if self.deny and any(p.search(url) for p in self.deny):
            return False

        if self.allow_domains or self.deny_domains:
            host = (urlsplit(url).hostname or "").lower()
            if self.allow_domains and not any(host == d or host.endswith("." + d) for d in self.allow_domains):
                return False
            if self.deny_domains and any(host == d or host.endswith("." + d) for d in self.deny_domains):
                return False
        return True

    def _compile_patterns(self, patterns: Union[str, Pattern[str], Iterable[Union[str, Pattern[str]]]]) -> Tuple[Pattern[str], ...]:
        if isinstance(patterns, (str, Pattern)):
            patterns = (patterns,)
        return tuple(re_compile(p) if isinstance(p, str) else p for p in patterns)

    def _to_str_tuple(self, values: Union[str, Iterable[str]]) -> Tuple[str, ...]:
        if isinstance(values, str):
            values = (values,)
        return tuple(str(v) for v in values)

    def _filler(self, value: Any) -> Any:
        return value

    def _url_extensions(self, url: str) -> Set[str]:
        return set(url.split(".")[-1] for url in url.split("/") if "." in url)
