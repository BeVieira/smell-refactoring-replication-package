    def process_unknow(self, elm, stag):
        DIRECT_TAGS = self.__direct_tags
        if stag in DIRECT_TAGS:
            return self.process_children(elm)
        elif stag[-2:] == "Pr":
            return Pr(elm)
        else:
            return None
