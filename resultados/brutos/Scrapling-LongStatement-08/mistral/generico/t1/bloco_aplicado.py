    from itertools import ifilter

    class Selector:
        def __iter__(self):
            return self

        def find(self, predicate):
            return next(ifilter(predicate, self), None)

    def search(selector: Selector, func: Callable[[Selector], bool]) -> Optional[Selector]:
        return selector.find(lambda s: func(s))
