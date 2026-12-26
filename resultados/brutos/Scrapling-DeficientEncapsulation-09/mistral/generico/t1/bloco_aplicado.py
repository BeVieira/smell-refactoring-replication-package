from typing import Optional, List, Dict, Any, Union, AsyncGenerator
import io
import gzip
import csv
from urllib.error import URLError, ContentDecodingError
from scrapy.exceptions import NotImplemented
from scrapy.utils.response import get_content_charset
from scrapy.utils.python import to_bytes
from scrapy.utils.log import configure_logging

configure_logging()

class CSVFeedSpider:
    delimiter = ","
    quotechar = '"'
    headers: Optional[List[str]] = None

    async def parse(self, response: "Response", **kwargs) -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        content_type = response.headers.get("content-type") if response.headers else None
        try:
            if content_type and content_type.startswith("gzip"):
                body = gzip.decompress(to_bytes(response.body))
            else:
                body = response.body
        except (OSError, URLError, ContentDecodingError) as e:
            self.logger.warning(f"Failed to decompress feed: {e}")
            return

        text = body.decode(get_content_charset(response), errors="replace").removeprefix("\N{BYTE ORDER MARK}").replace(b"\n", b"\r\n")
        reader = csv.DictReader(io.BytesIO(text), delimiter=self.delimiter, quotechar=self.quotechar)
        if self.headers is None:
            self.headers = next(reader)
        for row in reader:
            async for result in self.parse_row(response, dict(row)):
                yield result

    async def parse_row(self, response: "Response", row: Dict[str, Any]) -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        yield from (self._parse_row(row) for _ in range(response.follow_allows))

    async def _parse_row(self, row: Dict[str, Any]) -> Union[Dict[str, Any], Request]:
        if not self._can_yield_request():
            return row

        for request in self._get_requests_from_row(row):
            yield request
        return row

    def _can_yield_request(self) -> bool:
        return hasattr(self, "_rules") and self._rules

    def _get_requests_from_row(self, row: Dict[str, Any]) -> Iterable[Request]:
        for rule in self._rules:
            yield rule.follow(response=None, **row)
