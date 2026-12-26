class XMLFeedSpider(Spider):

    itertag = "item"
    namespaces = ()

    async def parse(self, response: "Response") -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        content_type = response.headers.get("content-type") if response.headers else None
        body = _decompress(response.body, content_type)

        try:
            root = etree.fromstring(body)
        except etree.XMLSyntaxError as e:
            self.logger.warning(f"Failed to parse XML feed from {response.url}: {e}")
            return

        for node in self._iter_nodes(root):
            async for result in self.parse_node(response, node):
                yield result

    async def parse_node(
        self, response: "Response", node: _Element
    ) -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        yield from self._process_node(response, node)

    def _process_node(self, response: "Response", node: _Element) -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        """Override to process one feed node; `node` is a namespace-stripped `lxml` element."""
        if not self._is_wanted_tag(node):
            return
        yield self._parse_node(response, node)

    def _is_wanted_tag(self, node: _Element) -> bool:
        uri, name = self._wanted_tag()
        qname = etree.QName(node.tag)
        return qname.localname == name and (uri is None or qname.namespace == uri)

    def _wanted_tag(self) -> Tuple[Optional[str], str]:
        prefix, _, name = self.itertag.rpartition(":")
        if not prefix:
            return None, name
        uri = dict(self.namespaces).get(prefix)
        if not uri:
            raise ValueError(f"`itertag` prefix {prefix!r} is not defined in `namespaces`")
        return uri, name

    def _iter_nodes(self, root: _Element) -> Iterator[_Element]:
        for el in root.iter():
            if isinstance(el.tag, str):
                yield self._strip_namespaces(el)

    @staticmethod
    def _strip_namespaces(node: _Element) -> _Element:
        node = deepcopy(node)
        for el in node.iter():
            if isinstance(el.tag, str):
                el.tag = etree.QName(el.tag).localname
            for key in list(el.attrib):
                if isinstance(key, str) and key.startswith("{"):
                    el.attrib[etree.QName(key).localname] = el.attrib.pop(key)
        etree.cleanup_namespaces(node)
        return node
