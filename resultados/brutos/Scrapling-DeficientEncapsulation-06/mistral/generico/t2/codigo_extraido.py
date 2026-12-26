from typing import Union, Iterable, Callable, Tuple, List, Set, Dict
import re
from urllib.parse import urlsplit, urljoin, urlunparse, validators
from html5lib.defs import HTML5_WHITESPACE
from html5lib.treebuilders.html5.serializer import strip_html5_whitespace
from scrapy.utils.url import canonicalize_url, safe_url_string
from collections import ChainMap

class _LinkExtractorHelper:
    @staticmethod
    def _compile_patterns(patterns: Union[str, tuple[str, ...], tuple[re.Pattern, ...]]) -> tuple[re.Pattern, ...]:
        if isinstance(patterns, str):
            return (re.compile(patterns),)
        return tuple(re.compile(pattern) for pattern in patterns)

    @staticmethod
    def _to_str_tuple(items: Union[str, Iterable[str]]) -> tuple[str, ...]:
        if isinstance(items, str):
            return (items,)
        return tuple(items)

class LinkExtractor:
    def __init__(
        self,
        allow: Union[str, re.Pattern, tuple[re.Pattern, ...]] = (),
        deny: Union[str, re.Pattern, tuple[re.Pattern, ...]] = (),
        allow_domains: Iterable[str] = (),
        deny_domains: Iterable[str] = (),
        restrict_css: Iterable[str] = (),
        restrict_xpath: Iterable[str] = (),
        tags: Iterable[str] = ("a", "area"),
        attrs: Iterable[str] = ("href",),
        canonicalize: bool = True,
        strip: bool = True,
        keep_fragment: bool = False,
        deny_extensions: Iterable[str] = None,
        process: Callable[[Any], Any] | None = None,
    ):
        self._allow = self._compile_patterns(allow)
        self._deny = self._compile_patterns(deny)
        self._allow_domains = tuple(d.lower() for d in _LinkExtractorHelper._to_str_tuple(allow_domains))
        self._deny_domains = tuple(d.lower() for d in _LinkExtractorHelper._to_str_tuple(deny_domains))
        self._restrict_css = _LinkExtractorHelper._to_str_tuple(restrict_css)
        self._restrict_xpath = _LinkExtractorHelper._to_str_tuple(restrict_xpath)
        self._tags = tuple(tags)
        self._attrs = tuple(attrs)
        self._canonicalize = canonicalize
        self._strip = strip
        self._keep_fragment = keep_fragment
        self._deny_extensions = set(
            (ext.lower().lstrip(".") for ext in deny_extensions) if deny_extensions is not None else IGNORED_EXTENSIONS
        )
        self._process = process if callable(process) else _LinkExtractorHelper._filler

    def extract(self, response: "Response") -> List[str]:
        scopes = self._get_scopes(response)
        out = self._filter_urls(scopes)
        return list(dict.fromkeys(out))

    def matches(self, url: str) -> bool:
        return self._url_passes(url)

    def _get_scopes(self, response: "Response") -> List[Any]:
        scopes: List[Any] = []
        if self._restrict_xpath:
            scopes.extend(response.xpath(xpath) for xpath in self._restrict_xpath)
        if self._restrict_css:
            scopes.extend(response.css(css) for css in self._restrict_css)
        if not self._restrict_xpath and not self._restrict_css:
            scopes = [response]
        return scopes

    def _filter_urls(self, scopes: List[Any]) -> List[str]:
        out: List[str] = []
        for scope in scopes:
            for url in self._get_links(scope):
                if url:
                    out.append(self._process_url(url))
        return out

    def _get_links(self, scope: Any) -> Iterable[str]:
        search_selector = "| ".join([f"descendant-or-self::{tag}/@{attr}" for tag in self._tags for attr in self._attrs])
        for url in scope._root.xpath(search_selector):
            if not url:
                continue
            yield str(url)

    def _process_url(self, url: str) -> str:
        if self._strip:
            url = strip_html5_whitespace(url)
            if not url:
                return ""
        try:
            url = str(response.urljoin(url))
        except ValueError:
            return ""
        url = self._process(url)
        if not url:
            return ""

        try:
            if self._canonicalize:
                url = canonicalize_url(url, keep_fragments=self._keep_fragment)
            url = safe_url_string(url, encoding=response.encoding)
        except ValueError:
            return ""

        return url

    def _url_passes(self, url: str) -> bool:
        if url.split("://", 1)[0] not in validators.scheme:
            return False

        if self._deny_extensions and any(ext in self._deny_extensions for ext in _LinkExtractorHelper._url_extensions(url)):
            return False

        if self._allow and not any(p.search(url) for p in self._allow):
            return False
        if self._deny and any(p.search(url) for p in self._deny):
            return False

        if self._allow_domains or self._deny_domains:
            host = (urlsplit(url).hostname or "").lower()
            if self._allow_domains and not any(host == d or host.endswith("." + d) for d in self._allow_domains):
                return False
            if self._deny_domains and any(host == d or host.endswith("." + d) for d in self._deny_domains):
                return False
        return True

    @staticmethod
    def _url_extensions(url: str) -> Iterable[str]:
        scheme, netloc, path, params, query, fragment = urlsplit(url)
        if not path:
            return ()
        path_parts = path.split("/")
        if path_parts[-1] in (".", ".."):
            return ()
        return (part.lower() for part in path_parts[1:] if part and part.startswith("."))
