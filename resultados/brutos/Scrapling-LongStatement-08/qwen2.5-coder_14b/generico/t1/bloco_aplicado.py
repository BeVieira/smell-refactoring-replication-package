    from typing import Callable, Optional

    class Selector:
        def search(self, func: Callable[["Selector"], bool]) -> Optional["Selector"]:
            return next((element for element in self if func(element)), None)
