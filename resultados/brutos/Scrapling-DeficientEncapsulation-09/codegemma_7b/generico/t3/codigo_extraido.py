from io import StringIO
from typing import AsyncGenerator, Dict, List, Optional, Union
from csv import DictReader

from scrapy import Spider, Request


class CSVFeedSpider(Spider):
    """A Spider that iterates over the rows of a CSV feed."""

    delimiter: str = ","
    quotechar: str = '"'
    headers: Optional[List[str]] = None

    def _decompress(self, body: bytes, content_type: str) -> bytes:
        """Decompresses the feed body based on the content-type header."""
        try:
            return _decompress(body, content_type)
        except OSError as e:
            self.logger.warning(f"Failed to decompress feed: {e}")
            return b""

    async def parse(self, response: "Response") -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        """Read the feed's rows and dispatch each one to `parse_row`."""
        body = self._decompress(response.body, response.headers.get("content-type"))

        text = body.decode(response.encoding or "utf-8", errors="replace").removeprefix("\N{BYTE ORDER MARK}")
        reader = DictReader(
            StringIO(text, newline=""), fieldnames=self.headers, delimiter=self.delimiter, quotechar=self.quotechar
        )

        for row in reader:
            if row:
                async for result in self.parse_row(response, row):
                    yield result

    async def parse_row(
        self, response: "Response", row: Dict[str, Any]
    ) -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        """Override to process one feed row as a `{column: value}` dictionary."""
        raise NotImplementedError(f"{self.__class__.__name__} must implement parse_row() method")

