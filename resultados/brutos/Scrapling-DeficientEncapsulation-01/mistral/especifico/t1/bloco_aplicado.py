class Selector:
    def __init__(self, root):
        self.root = root

    @property
    def parent(self):
        return self.root.getparent() if self.root else None

    @property
    def attrib(self):
        return self.root.attrib

    @property
    def tag(self):
        return self.root.tag

    def _is_text_node(self, node):
        return node.tag == 'text'

    def _get_id(self):
        return self.attrib.get("id")

    def _get_tag_with_counter(self, counter):
        for child in self.parent.iterchildren():
            counter[child.tag] += 1
            if child == self.root:
                return f"{self.tag}:nth-of-type({counter[self.tag]})" if self.is_css else f"[{counter[self.tag]}]"
        return self.tag

    def _general_selection(self, selection, full_path):
        css = selection.lower() == "css"
        if self._is_text_node(self.root):
            return ""

        selectorPath = []
        target = self
        while target is not None:
            if target.parent:
                id_ = self._get_id()
                if id_:
                    part = f"#{id_}" if css else f"*[@id='{id_}']"
                    selectorPath.append(part)
                    if not full_path:
                        return " > ".join(reversed(selectorPath)) if css else "//*" + "/".join(reversed(selectorPath))
                else:
                    part = self._get_tag_with_counter({self.tag: 1})
                    selectorPath.append(part)
                    counter = {self.tag: 1}

                target = target.parent
                if target is None or target.tag == "html":
                    return " > ".join(reversed(selectorPath)) if css else "//" + "/".join(reversed(selectorPath))
            else:
                break

        for tag, count in counter.items():
            part = self._get_tag_with_counter({tag: count})
            selectorPath.append(part)

        return " > ".join(reversed(selectorPath)) if css else "//" + "/".join(reversed(selectorPath))

    @property
    def generate_css_selector(self):
        return self._general_selection("css", False)

    @property
    def generate_full_css_selector(self):
        return self._general_selection("css", True)

    @property
    def generate_xpath_selector(self):
        return self._general_selection("xpath", False)

    @property
    def generate_full_xpath_selector(self):
        return self._general_selection("xpath", True)
