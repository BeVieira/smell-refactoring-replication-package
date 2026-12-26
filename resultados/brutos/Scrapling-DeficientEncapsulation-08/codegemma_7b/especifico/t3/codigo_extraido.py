class XMLFeedSpider(Spider):
    """A Spider that iterates over the nodes of an XML feed (RSS, Atom, product feeds, etc.).

    Override `parse_node()` to process each node matching `itertag`. Gzipped feeds are decompressed automatically.

    Each node is passed as a namespace-stripped `lxml` element, so `node.findtext("title")` and case-sensitive
    `node.xpath(...)` work on any feed without namespace maps.

    :cvar itertag: Name of the node to iterate over. A plain name ("item") matches regardless of namespace;
        a prefixed name ("media:content") matches only the namespace the prefix maps to in `namespaces`.
    :cvar namespaces: Tuple of `(prefix, uri)` pairs defining the prefixes usable in `itertag`.
    """

    itertag: str = "item"
    namespaces: Tuple[Tuple[str, str], ...] = ()

    async def parse(self, response: "Response") -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        """Iterate over the feed's `itertag` nodes and dispatch each one to `parse_node`."""
        content_type = response.headers.get("content-type") if response.headers else None
        try:
            body = decompress(response.body, content_type)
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
        self, response: "Response", node: _Element
    ) -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        """Override to process one feed node; `node` is a namespace-stripped `lxml` element."""
        return await self._process_node(response, node)

    async def _process_node(self, response: "Response", node: _Element) -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        """Internal method to process one feed node."""
        return await self._process_node_helper(response, node)

    async def _process_node_helper(self, response: "Response", node: _Element) -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        """Internal method to process one feed node."""
        raise NotImplementedError(f"{self.__class__.__name__} must implement parse_node() method")
        yield  # Make this a generator for type checkers

    def _wanted_tag(self) -> Tuple[Optional[str], str]:
        """Resolve `itertag` into a `(namespace uri or None, localname)` pair."""
        prefix, _, name = self.itertag.rpartition(":")
        if not prefix:
            return None, name
        uri = dict(self.namespaces).get(prefix)
        if not uri:
            raise ValueError(f"`itertag` prefix {prefix!r} is not defined in `namespaces`")
        return uri, name

    def _iter_nodes(self, root: _Element) -> Iterator[_Element]:
        uri, name = self._wanted_tag()
        for el in root.iter():
            if isinstance(el.tag, str):
                qname = etree.QName(el.tag)
                if qname.localname == name and (uri is None or qname.namespace == uri):
                    yield self._strip_namespaces(el)

    @staticmethod
    def _strip_namespaces(node: _Element) -> _Element:
        """Return a copy of `node` with namespaces removed from every tag and attribute."""
        node = deepcopy(node)
        for el in node.iter():
            if isinstance(el.tag, str):
                el.tag = etree.QName(el.tag).localname
            for key in list(el.attrib):
                if isinstance(key, str) and key.startswith("{"):
                    el.attrib[etree.QName(key).localname] = el.attrib.pop(key)
        etree.cleanup_namespaces(node)
        return node

def decompress(body: bytes, content_type: str) -> bytes:
    """Decompresses the given body based on the content type."""
    if content_type and content_type.startswith("gzip"):
        return gzip.decompress(body)
    return body
