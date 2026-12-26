class SelectorsGeneration:
    class _GeneralSelection:
        def __init__(self, root):
            self._root = root
            self._current = None

        def _get_selector_part(self, css, tag, id_, classes_, position):
            part = tag
            if id_:
                part = f"#{id_}"
            if classes_:
                part += f".{'.'.join(classes_.split())}"
            if position:
                part += f":nth-of-type({position})" if css else f"[{position}]"
            return part

        def _get_current_node(self):
            current = self._current
            while current is not None:
                if current.tag != "text":
                    self._current = current
                    return current
                current = current.tail
            return None

        def _general_selection(self, selection, full_path):
            if not self._current:
                self._current = self._get_current_node()
            if not self._current:
                return ""

            selector_path = []
            while self._current:
                id_ = self._current.attrib.get("id")
                tag = self._current.tag
                classes_ = self._current.attrib.get("class", "").split()
                position = None
                for child in self._current.iterchildren():
                    if child._root == self._root:
                        position = self._current.iterchildren().index(child) + 1
                part = self._get_selector_part(selection == "css", tag, id_, classes_, position)
                selector_path.append(part)
                if not full_path:
                    if selection == "css":
                        self._current = self._current.getparent()
                    else:
                        self._current = None
                else:
                    self._current = self._get_current_node()

            return " > ".join(reversed(selector_path)) if selection == "css" else "//" + "/".join(reversed(selector_path))

    def _is_text_node(self, node):
        return node.tag == "text"

    def _get_selector(self, selector_type):
        return self._GeneralSelection(self._root)._general_selection(selector_type, False)

    def _get_full_selector(self, selector_type):
        return self._GeneralSelection(self._root)._general_selection(selector_type, True)

    @property
    def generate_css_selector(self) -> str:
        return self._get_selector("css")

    @property
    def generate_full_css_selector(self) -> str:
        return self._get_full_selector("css")

    @property
    def generate_xpath_selector(self) -> str:
        return self._get_selector("xpath")

    @property
    def generate_full_xpath_selector(self) -> str:
        return self._get_full_selector("xpath")
