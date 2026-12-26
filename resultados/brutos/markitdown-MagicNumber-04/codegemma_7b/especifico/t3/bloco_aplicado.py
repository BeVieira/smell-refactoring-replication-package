    DIRECT_TAGS = {"Pr"}

    def process_unknow(self, elm, stag):
        if stag in self.__direct_tags or stag.endswith(tuple(DIRECT_TAGS)):
            return Pr(elm)
        else:
            return self.process_children(elm)
