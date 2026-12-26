    def search(self, func: Callable[["Selector"], bool]) -> Optional["Selector"]:
        for element in self:
            if func(element):
                return element
        return None

    def find_first_match(elements, func):
        for element in elements:
            if func(element):
                return element
        return None

    def search(self, func: Callable[["Selector"], bool]):
        return find_first_match(self, func)
