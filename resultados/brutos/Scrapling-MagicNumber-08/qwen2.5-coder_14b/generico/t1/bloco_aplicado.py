    from typing import List, Union
    from threading import RLock

    class PageInfo:
        def __init__(self, page: Union['SyncPage', 'AsyncPage']):
            self.page = page

    class SyncPage:
        pass

    class AsyncPage:
        pass

    class MyClass:
        def __init__(self, max_pages: int = 5):
            self.max_pages = max_pages
            self.pages: List[PageInfo] = []
            self._lock = RLock()
