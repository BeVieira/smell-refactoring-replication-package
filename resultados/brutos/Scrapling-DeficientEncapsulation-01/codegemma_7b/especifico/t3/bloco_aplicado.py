class SelectorsGeneration:
    """
    Functions for generating selectors
    Trying to generate selectors like Firefox or maybe cleaner ones!? Ehm
    Inspiration: https://searchfox.org/mozilla-central/source/devtools/shared/inspector/css-logic.js#591
    """

    def _general_selection(self: Any, selection: str = "css", full_path: bool = False) -> str:
        """Generate a selector for the current element.
        :return: A string of the generated selector.
        """
        if self._is_text_node(self._root):
            return ""

        def get_selector_part(target):
            if target.attrib.get("id"):
                return f"#{target.attrib['id']}" if selection.lower() == "css" else f"*[@id='{target.attrib['id']}']"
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
                    part += f":nth-of-type({position})" if selection.lower() == "css" else f"[{position}]"

                return part

        selectorPath = []
        target = self
        while target is not None:
            if target.parent:
                selectorPath.append(get_selector_part(target))
                target = target.parent
            else:
                break

        if full_path:
            return " > ".join(reversed(selectorPath)) if selection.lower() == "css" else "//" + "/".join(reversed(selectorPath))
        else:
            return selectorPath[-1]

    def generate_css_selector(self: Any) -> str:
        """Generate a CSS selector for the current element
        :return: A string of the generated selector.
        """
        return self._general_selection()

    def generate_full_css_selector(self: Any) -> str:
        """Generate a complete CSS selector for the current element
        :return: A string of the generated selector.
        """
        return self._general_selection(full_path=True)

    def generate_xpath_selector(self: Any) -> str:
        """Generate an XPath selector for the current element
        :return: A string of the generated selector.
        """
        return self._general_selection("xpath")

    def generate_full_xpath_selector(self: Any) -> str:
        """Generate a complete XPath selector for the current element
        :return: A string of the generated selector.
        """
        return self._general_selection("xpath", full_path=True)
