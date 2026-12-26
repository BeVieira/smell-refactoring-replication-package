    MAX_PAGES = 5

    class PageInfo:
        pass

    class SyncPage:
        pass

    class AsyncPage:
        pass

    class RLock:
        pass

    class MyClass:
        def __init__(self, max_pages: int = MAX_PAGES):
            self.max_pages = max_pages
            self.pages: List[PageInfo[SyncPage] | PageInfo[AsyncPage]] = []
            self._lock = RLock()
