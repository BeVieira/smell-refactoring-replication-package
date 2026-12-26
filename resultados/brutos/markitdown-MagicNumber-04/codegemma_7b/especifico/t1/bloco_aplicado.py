    DIRECT_TAGS = {"Pr"}

    def process_unknow(self, elm, stag):
        if stag in self.__direct_tags:
            return self.process_children(elm)
        elif stag[-2:] in DIRECT_TAGS:
            return Pr(elm)
        else:
            return None
