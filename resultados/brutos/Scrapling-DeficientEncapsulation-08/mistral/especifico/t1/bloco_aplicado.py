class XMLFeedSpider:
    itertag = "item"
    namespaces = ()

    def _get_namespaces(self):
        return self.namespaces

    def _get_itertag(self):
        return self.itertag

    async def parse(self, response):
        content_type = response.headers.get("content-type") if response.headers else None
        try:
            body = await self._decompress(response.body, content_type)
        except OSError as e:
            self.logger.warning(f"Failed to decompress feed: {e}")
            return

        try:
            root = etree.fromstring(body)
        except etree.XMLSyntaxError as e:
            self.logger.warning(f"Failed to parse XML feed from {response.url}: {e}")
            return

        uri, name = self._get_itertag_namespace()
        for node in self._iter_nodes(root, uri, name):
            async for result in self.parse_node(response, node):
                yield result

    async def _decompress(self, data, content_type):
        if content_type and content_type.startswith("gzip"):
            import gzip
            return gzip.decompress(data)
        return data

    def _get_itertag_namespace(self):
        prefix, _, name = self._get_itertag().rpartition(":")
        if not prefix:
            return None, name
        uri = next((ns for ns in self._get_namespaces() if ns[0] == prefix), None)
        return uri, name

    def _iter_nodes(self, root, uri, name):
        for el in root.iter():
            if isinstance(el.tag, str):
                qname = etree.QName(el.tag)
                if qname.localname == name and (uri is None or qname.namespace == uri):
                    yield self._strip_namespaces(el)

    @staticmethod
    def _strip_namespaces(node):
        node = deepcopy(node)
        for el in node.iter():
            if isinstance(el.tag, str):
                el.tag = etree.QName(el.tag).localname
            for key in list(el.attrib):
                if isinstance(key, str) and key.startswith("{"):
                    el.attrib[etree.QName(key).localname] = el.attrib.pop(key)
        etree.cleanup_namespaces(node)
        return node
