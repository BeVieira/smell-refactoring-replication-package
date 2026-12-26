@dataclass
class PageInfo(Generic[PageType]):
    """Information about the page and its current state"""

    __slots__ = ("page", "state", "url")
    page: PageType
    state: PageState
    url: Optional[str]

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

    def is_same_page(self, other_page: "PageInfo"):
        """Comparing this page to another page object."""
        if type(other_page) is not type(self):
            return NotImplemented
        return self.page == other_page.page
