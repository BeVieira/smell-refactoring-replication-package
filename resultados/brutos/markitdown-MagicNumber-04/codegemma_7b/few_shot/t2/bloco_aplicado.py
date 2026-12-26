    DIRECT_TAGS = set(self.__direct_tags)

    def process_unknow(self, elm, stag):
        if stag in DIRECT_TAGS:
            return self.process_children(elm)
        elif stag.endswith("Pr"):
            return Pr(elm)
        else:
            return None
