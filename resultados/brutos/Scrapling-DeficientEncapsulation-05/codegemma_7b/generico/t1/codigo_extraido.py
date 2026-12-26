from dataclasses import dataclass
from typing import Generic, Optional

class PageState:
    BUSY = "busy"
    READY = "ready"
    ERROR = "error"

@dataclass
class PageInfo(Generic[PageType]):
    """Information about the page and its current state"""

    page: PageType
    state: PageState = PageState.READY
    url: Optional[str] = None

    def mark_busy(self, url: str = ""):
        """Mark the page as busy"""
        self.state = PageState.BUSY
        self.url = url

    def mark_ready(self):
        """Mark the page as ready to be reused by the next request"""
        self.state = PageState.READY
        self.url = None

    def mark_error(self):
        """Mark the page as having an error"""
        self.state = PageState.ERROR

    def __repr__(self):
        return f'Page(URL="{self.url!r}", state={self.state!r})'

    def __eq__(self, other_page):
        """Comparing this page to another page object."""
        if other_page.__class__ is not self.__class__:
            return NotImplemented
        return self.page == other_page.page
