    def search(self, func: Callable[["Selector"], bool]) -> Optional["Selector"]:
        """Loop over all current elements and return the first element that matches the passed function
        :param func: A function that takes each element as an argument and returns True/False
        :return: The first element that match the function or ``None`` otherwise.
        """
        for element in self:
            if self._matches(func, element):
                return element
        return None

    def _matches(self, func: Callable[["Selector"], bool], element: "Selector") -> bool:
        return func(element)
