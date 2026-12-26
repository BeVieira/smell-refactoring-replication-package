class SelectorsGeneration:
    """
    Functions for generating selectors
    """

    def _general_selection(self, selection: str = "css", full_path: bool = False) -> str:
        """Generate a selector for the current element.

        :param selection: The type of selector to generate ("css" or "xpath").
        :param full_path: Whether to generate a full path selector.
        :return: A string of the generated selector.
        """

        if self._is_text_node(self._root):
            return ""

        selector_path = []
        target = self

        while target is not None:
            if target.parent:
                if target.attrib.get("id"):
                    part = f"#{target.attrib['id']}" if selection == "css" else f"*[@id='{target.attrib['id']}']"
                    selector_path.append(part)
                else:
                    part = f"{target.tag}"
                    counter = {}
                    position = 1

                    for child in target.parent.children:
                        counter.setdefault(child.tag, 0)
                        counter[child.tag] += 1

                        if child._root == target._root:
                            position = counter[child.tag]

                    if counter[target.tag] > 1:
                        part += f":nth-of-type({position})" if selection == "css" else f"[{position}]"

                    selector_path.append(part)

                target = target.parent

            else:
                break

        return " > ".join(reversed(selector_path)) if selection == "css" else "//" + "/".join(reversed(selector_path))

    @property
    def generate_css_selector(self) -> str:
        return self._general_selection("css")

    @property
    def generate_full_css_selector(self) -> str:
        return self._general_selection("css", full_path=True)

    @property
    def generate_xpath_selector(self) -> str:
        return self._general_selection("xpath")

    @property
    def generate_full_xpath_selector(self) -> str:
        return self._general_selection("xpath", full_path=True)
