from typing import Generic, Optional, TypeVar, final
from dataclasses import dataclass, field
from urllib.parse import urlparse

PageType = TypeVar("PageType")
PageState = str

@final
@dataclass(slots=("page", "state", "url"))
class PageInfo:
    page: PageType
    state: PageState = "ready"
    url: Optional[str] = None

    def mark_busy(self, url: Optional[str] = None) -> None:
        if url:
            self.url = url
        self.state = "busy"

    def mark_ready(self) -> None:
        self.state = "ready"
        self.url = None

    def mark_error(self) -> None:
        self.state = "error"

    def __repr__(self) -> str:
        url = self.url or ""
        parsed_url = urlparse(url)
        return f'Page(URL="{parsed_url.scheme}://{parsed_url.netloc}", state={self.state!r})'

    def __eq__(self, other_page: "PageInfo[PageType]") -> bool:
        return self.page == other_page.page
