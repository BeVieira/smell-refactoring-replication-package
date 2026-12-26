from copy import deepcopy
from typing import AsyncGenerator, Iterator, Optional, Tuple, Union

from lxml import etree
from scrapy import Spider, Request


class XMLFeedSpider(Spider):
    itertag: str = "item"
    namespaces: Tuple[Tuple[str, str], ...] = ()

    async def parse(self, response: "Response") -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        try:
            body = _decompress(response.body, response.headers.get("content-type"))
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

    @staticmethod
    def _strip_namespaces(node: etree._Element) -> etree._Element:
        node = deepcopy(node)
        for el in node.iter():
            if isinstance(el.tag, str):
                el.tag = etree.QName(el.tag).localname
            for key in list(el.attrib):
                if isinstance(key, str) and key.startswith("{"):
                    el.attrib[etree.QName(key).localname] = el.attrib.pop(key)
        etree.cleanup_namespaces(node)
        return node
