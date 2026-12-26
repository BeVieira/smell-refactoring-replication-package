    class Constants:
        MAGIC_NUMBER = 2

    class MyClass:
        def __init__(self):
            self.__direct_tags = []

        def process_unknow(self, elm, stag):
            if stag in self.__direct_tags:
                return self.process_children(elm)
            elif stag[-2:] == "Pr":
                return Pr(elm)
            else:
                return None
