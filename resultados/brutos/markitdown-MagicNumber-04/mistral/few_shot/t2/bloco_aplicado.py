    DIRECT_TAGS = ["direct1", "direct2", "direct3"]
    DIRECT_TAGS_SUFFIX = "Pr"

    def process_unknow(self, elm, stag):
        if stag in DIRECT_TAGS:
            return self.process_children(elm)
        elif stag.endswith(DIRECT_TAGS_SUFFIX):
            return Pr(elm)
        else:
            return None
