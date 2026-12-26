    def process_unknow(self, elm, stag):
        PR_TAG_SUFFIX = "Pr"
        if stag in self.__direct_tags:
            return self.process_children(elm)
        elif stag[-2:] == PR_TAG_SUFFIX:
            return Pr(elm)
        else:
            return None
