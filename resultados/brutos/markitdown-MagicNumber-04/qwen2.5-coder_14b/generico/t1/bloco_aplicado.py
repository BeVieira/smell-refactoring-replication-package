    def process_unknow(self, elm, stag):
        if stag in self.__direct_tags:
            return self.process_children(elm)
        elif self._ends_with_pr(stag):
            return Pr(elm)
        else:
            return None

    def _ends_with_pr(self, stag):
        return stag[-2:] == "Pr"
