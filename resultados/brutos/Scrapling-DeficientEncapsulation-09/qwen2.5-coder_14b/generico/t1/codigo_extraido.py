from typing import AsyncGenerator, Dict, Any, Optional, List
from io import StringIO
from csv import DictReader
from scrapy import Spider
from scrapy.http import Response
from scrapy.exceptions import NotSupported

class CSVFeedSpider(Spider):
    """A Spider that iterates over the rows of a CSV feed.

    Override `parse_row()` to process each row as a dictionary. Gzipped feeds are decompressed automatically.

    :cvar delimiter: The character separating fields.
    :cvar quotechar: The character enclosing fields that contain special characters.
    :cvar headers: The column names. When left unset, the first row of the feed is used as the header.
    """

    delimiter: str = ","
    quotechar: str = '"'
    headers: Optional[List[str]] = None

    async def parse(self, response: "Response") -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        """Read the feed's rows and dispatch each one to `parse_row`."""
        content_type = response.headers.get("content-type") if response.headers else None
        try:
            body = self._decompress(response.body, content_type)
        except OSError as e:
            self.logger.warning(f"Failed to decompress feed: {e}")
            return

        # Spreadsheet exports often start with a BOM, which would otherwise end up in the first column name
        text = body.decode(response.encoding or "utf-8", errors="replace").removeprefix("\N{BYTE ORDER MARK}")
        reader = DictReader(
            StringIO(text, newline=""), fieldnames=self.headers, delimiter=self.delimiter, quotechar=self.quotechar
        )
        for row in reader:
            async for result in self.parse_row(response, dict(row)):
                yield result

    async def parse_row(
        self, response: "Response", row: Dict[str, Any]
    ) -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        """Override to process one feed row as a `{column: value}` dictionary."""
        raise NotImplementedError(f"{self.__class__.__name__} must implement parse_row() method")
        yield  # Make this a generator for type checkers

    def _decompress(self, data: bytes, content_type: Optional[str]) -> bytes:
        """Decompress the data if it is in a supported compressed format."""
        if content_type and "gzip" in content_type:
            import gzip
            return gzip.decompress(data)
        return data
