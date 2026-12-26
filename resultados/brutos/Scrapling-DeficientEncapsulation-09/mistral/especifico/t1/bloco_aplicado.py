import gzip
import io
import csv

class CSVFeedSpiderHelper:
    def __init__(self, delimiter, quotechar):
        self.delimiter = delimiter
        self.quotechar = quotechar

    async def decompress(self, response):
        content_type = response.headers.get("content-type") if response.headers else None
        if content_type and content_type.endswith("gzip"):
            body_as_bytes = await response.body.read()
            body_as_text = gzip.decompress(body_as_bytes).decode("utf-8")
            return body_as_text
        return response.body.read().decode("utf-8")

class CSVFeedSpider(Spider):
    """A Spider that iterates over the rows of a CSV feed.

    Override `parse_row()` to process each row as a dictionary.

    :cvar delimiter: The character separating fields.
    :cvar quotechar: The character enclosing fields that contain special characters.
    :cvar headers: The column names. When left unset, the first row of the feed is used as the header.
    """

    delimiter: str = ","
    quotechar: str = '"'
    headers: Optional[List[str]] = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.csv_helper = CSVFeedSpiderHelper(self.delimiter, self.quotechar)

    async def parse(self, response: "Response") -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        """Read the feed's rows and dispatch each one to `parse_row`."""
        body = self.csv_helper.decompress(response)
        reader = csv.DictReader(io.StringIO(body), self.delimiter, self.quotechar)
        for row in reader:
            async for result in self.parse_row(response, dict(row)):
                yield result

    async def parse_row(
        self, response: "Response", row: Dict[str, Any]
    ) -> AsyncGenerator[Union[Dict[str, Any], Request, None], None]:
        """Override to process one feed row as a `{column: value}` dictionary."""
        raise NotImplementedError(f"{self.__class__.__name__} must implement parse_row() method")
        yield  # Make this a generator for type checkers
