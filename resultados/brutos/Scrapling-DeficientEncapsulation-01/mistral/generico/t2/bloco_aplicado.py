from typing import Dict

class SelectorsGeneration:
    class _GeneralSelection:
        def __init__(self, root):
            self._root = root

        def _get_selector_part(self, css, tag, id_, classes_, position):
            part = tag
            if id_:
                part = f"#{id_}"
            if classes_:
                part += f".{'.'.join(classes_.split())}"
            if position:
                part += f":nth-of-type({position})" if css else f"[{position}]"
            return part

        def _general_selection(self, selection, full_path):
            if self._is_text_node(self._root):
                return ""

            selector_path = []
            current = self
            while current is not None:
                if current.parent:
                    id_ = current.attrib.get("id")
                    tag = current.tag
                    classes_ = current.attrib.get("class", "").split()
                    position = None
                    for child in current.parent.children:
                        if child._root == current._root:
                            position = current.parent.children.index(child) + 1
                    part = self._get_selector_part(selection == "css", tag, id_, classes_, position)
                    selector_path.append(part)
                    if not full_path:
                        return " > ".join(reversed(selector_path)) if selection == "css" else "//*" + "/".join(reversed(selector_path))
                    current = current.parent
                else:
                    break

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
