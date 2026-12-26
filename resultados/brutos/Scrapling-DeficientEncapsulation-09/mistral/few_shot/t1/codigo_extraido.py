class CSVFeedSpider(Spider):
    delimiter: str = ","
    quotechar: str = '"'
    headers: Optional[List[str]] = None

    async def parse(self, response: "Response") -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        content_type = response.headers.get("content-type") if response.headers else None
        body = await self._decompress(response, content_type)
        # Spreadsheet exports often start with a BOM, which would otherwise end up in the first column name
        text = body.decode(response.encoding or "utf-8", errors="replace").removeprefix("\N{BYTE ORDER MARK}")
        reader = DictReader(
            StringIO(text, newline=""), fieldnames=self.headers, delimiter=self.delimiter, quotechar=self.quotechar
        )
        for row in reader:
            async for result in self.parse_row(response, dict(row)):
                yield result

    async def _decompress(self, response: "Response", content_type: str) -> bytes:
        import gzip
        if content_type and content_type.startswith("gzip"):
            return gzip.decompress(response.body)
        return response.body

    async def parse_row(
        self, response: "Response", row: Dict[str, Any]
    ) -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        raise NotImplementedError(f"{self.__class__.__name__} must implement parse_row() method")
        yield  # Make this a generator for type checkers
