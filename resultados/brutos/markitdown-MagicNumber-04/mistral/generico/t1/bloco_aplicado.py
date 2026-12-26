    from collections.abc import Iterable

    class Pr:
        def __init__(self, elm):
            self.elm = elm

        def __iter__(self):
            yield self.elm

    class Processor:
        def __init__(self):
            self.__direct_tags = set()

        def __iadd__(self, other):
            if isinstance(other, str) and other[-2:] == "Pr":
                self.__direct_tags.add(other)
            return self

        def process_unknown(self, elm, stag):
            if stag in self.__direct_tags:
                return self.process_children(elm)
            elif isinstance(elm, Iterable) and any(stag[-2:] == tag[-2:] and tag in self.__direct_tags for tag in elm):
                return Pr(elm)
            return None

        def process_children(self, elm):
            if isinstance(elm, Iterable):
                return type(self)(self + [stag for el, stag in elm]) if elm else None
            return None
