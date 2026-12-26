    MAX_DEFAULT_PAGES = 5


    class MyClass:
        def __init__(self, max_pages: int = MAX_DEFAULT_PAGES):
            self.max_pages = max_pages
            self.pages: List[PageInfo[SyncPage] | PageInfo[AsyncPage]] = []
            self._lock = RLock()
