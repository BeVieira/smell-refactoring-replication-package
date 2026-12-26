    def search(self, func: Callable[["Selector"], bool]) -> Optional["Selector"]:
        for element in self:
            if func_check(element):
                return element
        return None

    def func_check(element: "Selector") -> bool:
        return func(element)
