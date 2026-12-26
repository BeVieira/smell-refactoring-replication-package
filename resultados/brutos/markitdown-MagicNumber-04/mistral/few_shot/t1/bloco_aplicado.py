    DIRECT_TAGS = ["direct1", "direct2", "direct3"]

    def process_unknow(self, elm, stag):
        if stag in DIRECT_TAGS:
            return self.process_children(elm)
        elif stag[-2:] == "Pr":
            return Pr(elm)
        else:
            return None
