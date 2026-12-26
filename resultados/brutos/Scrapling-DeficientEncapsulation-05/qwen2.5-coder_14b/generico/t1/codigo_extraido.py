from dataclasses import dataclass, field
from typing import Generic, Optional, TypeVar

PageType = TypeVar('PageType')
PageState = Literal["busy", "ready", "error"]

@dataclass
class PageInfo(Generic[PageType]):
    """Information about the page and its current state"""

    __slots__ = ("page", "state", "url")
    page: PageType
    state: PageState = field(default="ready")
    url: Optional[str] = field(default="")

    def mark_busy(self, url: str = ""):
        """Mark the page as busy"""
        self.state = "busy"
        self.url = url

    def mark_ready(self):
        """Mark the page as ready to be reused by the next request"""
        self.state = "ready"
        self.url = ""

    def mark_error(self):
        """Mark the page as having an error"""
        self.state = "error"

    def __repr__(self):
        return f'Page(URL="{self.url!r}", state={self.state!r})'

    def __eq__(self, other_page):
        """Comparing this page to another page object."""
        if not isinstance(other_page, self.__class__):
            return NotImplemented
        return self.page == other_page.page
