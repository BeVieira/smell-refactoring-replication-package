@dataclass
class PageInfo(Generic[PageType]):
    """Information about the page and its current state"""

    __slots__ = ("page", "state", "url")
    page: PageType
    state: PageState
    url: Optional[str]

    def mark_busy(self, url: str = ""):
        """Mark the page as busy"""
        self._set_state("busy", url)

    def mark_ready(self):
        """Mark the page as ready to be reused by the next request"""
        self._set_state("ready", "")

    def mark_error(self):
        """Mark the page as having an error"""
        self._set_state("error", "")

    def _set_state(self, new_state, url=None):
        self.state = new_state
        self.url = url

    def __repr__(self):
        return f'Page(URL="{self.url!r}", state={self.state!r})'

    def __eq__(self, other_page):
        """Comparing this page to another page object."""
        if not isinstance(other_page, self.__class__):
            return NotImplemented
        return self.page == other_page.page
