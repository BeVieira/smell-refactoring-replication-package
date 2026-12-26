    def search(self, func: Callable[["Selector"], bool]) -> Optional["Selector"]:
        for element in self:
            if func(element):
                return element
        return next((element for element in self if func(element)), None)
