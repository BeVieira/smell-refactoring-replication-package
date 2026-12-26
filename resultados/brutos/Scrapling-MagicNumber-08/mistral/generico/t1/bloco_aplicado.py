    from typing import List, TypeVar, Dict, Any, Type, Union, Lock
    from collections.abc import MutableSequence
    from threading import RLock

    PageInfoType = TypeVar('PageInfoType', bound='PageInfo')
    PageType = Union[SyncPage, AsyncPage]

    class PageInfo(MutableSequence):
        def __init__(self, page: PageType):
            self._page: PageType = page

        def __getitem__(self, index: int) -> PageType:
            return self._page

        def __setitem__(self, index: int, value: PageType) -> None:
            self._page = value

        def __len__(self) -> int:
            return 1

    class Book:
        __metaclass__ = ABCMeta

        def __init__(self, max_pages: int = 5):
            self.max_pages = max_pages
            self.pages: List[PageInfoType] = []
            self._lock: Lock = RLock()
