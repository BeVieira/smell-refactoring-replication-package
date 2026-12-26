    def search(self, func: Callable[["Selector"], bool]) -> Optional["Selector"]:
        """Loop over all current elements and return the first element that matches the passed function
        :param func: A function that takes each element as an argument and returns True/False
        :return: The first element that match the function or ``None`` otherwise.
        """
        for element in self:
            if func(element):
                return element

        return None

    def find_first_match(self, elements: Iterable["Selector"], func: Callable[["Selector"], bool]) -> Optional["Selector"]:
        """Finds the first element in an iterable that matches a function.
        :param elements: An iterable of elements.
        :param func: A function that takes each element as an argument and returns True/False.
        :return: The first element that matches the function or `None` otherwise.
        """
        for element in elements:
            if func(element):
                return element

        return None
