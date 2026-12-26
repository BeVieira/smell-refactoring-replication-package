    class MyClass:
        DEFAULT_MAX_PAGES = 5

        def __init__(self, max_pages: int = DEFAULT_MAX_PAGES):
            self.max_pages = max_pages
            self.pages: List[PageInfo[SyncPage] | PageInfo[AsyncPage]] = []
            self._lock = RLock()
