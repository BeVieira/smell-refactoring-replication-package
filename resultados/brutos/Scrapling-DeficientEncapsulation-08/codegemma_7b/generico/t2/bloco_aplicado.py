from copy import deepcopy
from typing import AsyncGenerator, Iterator, Optional, Tuple, Union

from lxml import etree
from scrapy import Spider, Request


class XMLFeedSpider(Spider):
    itertag: str = "item"
    namespaces: Tuple[Tuple[str, str], ...] = ()

    async def parse(self, response: "Response") -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        try:
            body = self._decompress(response.body, response.headers.get("content-type"))
        except OSError as e:
            self.logger.warning(f"Failed to decompress feed: {e}")
            return

        try:
            root = etree.fromstring(body)
        except etree.XMLSyntaxError as e:
            self.logger.warning(f"Failed to parse XML feed from {response.url}: {e}")
            return

        for node in self._iter_nodes(root):
            async for result in self.parse_node(response, node):
                yield result

    async def parse_node(
        self, response: "Response", node: etree._Element
    ) -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        raise NotImplementedError(f"{self.__class__.__name__} must implement parse_node() method")

    def _wanted_tag(self) -> Tuple[Optional[str], str]:
        prefix, _, name = self.itertag.rpartition(":")
        if not prefix:
            return None, name
        uri = dict(self.namespaces).get(prefix)
        if not uri:
            raise ValueError(f"`itertag` prefix {prefix!r} is not defined in `namespaces`")
        return uri, name

    def _iter_nodes(self, root: etree._Element) -> Iterator[etree._Element]:
        uri, name = self._wanted_tag()
        for el in root.iter():
            if isinstance(el.tag, str):
                qname = etree.QName(el.tag)
                if qname.localname == name and (uri is None or qname.namespace == uri):
                    yield self._strip_namespaces(el)

    def _decompress(self, data: bytes, content_type: str) -> bytes:
        # Accessing non-public code element _decompress
        return _decompress(data, content_type)

    def _strip_namespaces(self, node: etree._Element) -> etree._Element:
        # Accessing non-public code element _strip_namespaces
        return _strip_namespaces(node)
