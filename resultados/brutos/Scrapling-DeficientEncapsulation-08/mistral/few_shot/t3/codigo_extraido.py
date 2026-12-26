from typing import Optional, Union
import etree
from lxml import etree as lxml_etree

class XMLFeedSpider(Spider):

    class _XMLFeedSpiderPrivate:
        def __init__(self):
            self._decompress = _decompress

    def __init__(self):
        self._priv = XMLFeedSpider._XMLFeedSpiderPrivate()

    @property
    def decompress(self):
        return self._priv._decompress

    itertag = "item"
    namespaces = ()

    async def parse(self, response: "Response") -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        content_type = response.headers.get("content-type") if response.headers else None
        body = self.decompress(response.body, content_type)

        try:
            root = lxml_etree.fromstring(body)
        except lxml_etree.XMLSyntaxError as e:
            self.logger.warning(f"Failed to parse XML feed from {response.url}: {e}")
            return

        for node in self._iter_nodes(root):
            async for result in self.parse_node(response, node):
                yield result

    async def parse_node(
        self, response: "Response", node: lxml_etree._Element
    ) -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        yield from self._process_node(response, node)

    def _process_node(self, response: "Response", node: lxml_etree._Element) -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        """Override to process one feed node; `node` is a namespace-stripped `lxml` element."""
        if not self._is_wanted_tag(node):
            return
        yield self._parse_node(response, node)

    def _is_wanted_tag(self, node: lxml_etree._Element) -> bool:
        uri, name = self._wanted_tag()
        qname = node.tag.rpartition("}")[2]
        return qname == name and (uri is None or node.tag.startswith(uri + ":"))

    def _wanted_tag(self) -> Tuple[Optional[str], str]:
        prefix, _, name = self.itertag.rpartition(":")
        if not prefix:
            return None, name
        uri = dict(self.namespaces).get(prefix)
        if not uri:
            raise ValueError(f"`itertag` prefix {prefix!r} is not defined in `namespaces`")
        return uri, name

    def _iter_nodes(self, root: lxml_etree._Element) -> Iterator[lxml_etree._Element]:
        for el in root.iter():
            if isinstance(el.tag, str):
                yield self._strip_namespaces(el)

    @staticmethod
    def _strip_namespaces(node: lxml_etree._Element) -> lxml_etree._Element:
        node = lxml_etree.copy(node)
        for el in node.iter():
            if isinstance(el.tag, str):
                el.tag = el.tag.split(":")[-1]
            for key in list(el.attrib):
                if isinstance(key, str) and key.startswith("{"):
                    el.attrib[key.split(":")[-1]] = el.attrib.pop(key)
        lxml_etree.cleanup_namespaces(node)
        return node
