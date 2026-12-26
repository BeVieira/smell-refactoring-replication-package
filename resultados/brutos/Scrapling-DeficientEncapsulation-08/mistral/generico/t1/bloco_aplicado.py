from typing import Optional, Tuple, Union
from collections.abc import Iterator
import etree
import sys
import copy
import zlib
import gzip

class XMLFeedSpider:
    itertag: str = "item"
    namespaces: Tuple[Tuple[str, str], ...] = ()

    async def parse(self, response: "Response") -> Iterator[Union[Dict[str, Any], Request, None]]:
        content_type = response.headers.get("content-type") if response.headers else None
        try:
            body = self._decompress(response.body, content_type)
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
    ) -> Iterator[Union[Dict[str, Any], Request, None]]:
        ...

    def _wanted_tag(self) -> Optional[Tuple[str, str]]:
        prefix, _, name = self.itertag.partition(":")
        if not prefix:
            return None, name
        uri = next((ns[1] for ns in self.namespaces if ns[0] == prefix), None)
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
        node = copy.deepcopy(node)
        for el in node.iter():
            if isinstance(el.tag, str):
                el.tag = etree.QName(el.tag).localname
            for key in list(el.attrib):
                if isinstance(key, str) and key.startswith("{"):
                    el.attrib[etree.QName(key).localname] = el.attrib.pop(key)
        etree.cleanup_namespaces(node)
        return node

    @staticmethod
    def _decompress(data: bytes, content_type: Optional[str]) -> bytes:
        if content_type and content_type.startswith("gzip"):
            return gzip.decompress(data)
        if content_type and content_type.startswith("x-gzip"):
            return gzip.decompress(data)
        if content_type and zlib.decompressobj().decompress(data) != data:
            return zlib.decompress(data)
        return data
