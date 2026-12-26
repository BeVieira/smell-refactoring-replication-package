    def process_unknow(self, elm, stag):
        PR_TAG_SUFFIX = "Pr"
        PR_TAG_SUFFIX_LENGTH = len(PR_TAG_SUFFIX)
        
        if stag in self.__direct_tags:
            return self.process_children(elm)
        elif stag[-PR_TAG_SUFFIX_LENGTH:] == PR_TAG_SUFFIX:
            return Pr(elm)
        else:
            return None
