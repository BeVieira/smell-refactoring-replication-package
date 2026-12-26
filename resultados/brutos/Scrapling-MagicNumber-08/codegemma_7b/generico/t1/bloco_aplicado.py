    from typing import List, TypeVar

    T = TypeVar('T', bound='SyncPage' or 'AsyncPage')

    class PageInfo:
        pass

    class SyncPage:
        pass

    class AsyncPage:
        pass

    class Book:
        def __init__(self, max_pages: int = 5):
            self.max_pages = max_pages
            self.pages: List[PageInfo[T]] = []
            self._lock = RLock()
