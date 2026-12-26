    UNKNOWN_TAG_SUFFIX = "Pr"
    UNKNOWN_TAG_LENGTH = 2

    def process_unknow(self, elm, stag):
        if stag in self.__direct_tags:
            return self.process_children(elm)
        elif stag[-self.UNKNOWN_TAG_LENGTH:] == self.UNKNOWN_TAG_SUFFIX:
            return Pr(elm)
        else:
            return None
