class SelectorsGeneration:
    """
    Functions for generating selectors
    Trying to generate selectors like Firefox or maybe cleaner ones!? Ehm
    Inspiration: https://searchfox.org/mozilla-central/source/devtools/shared/inspector/css-logic.js#591
    """

    # Note: This is a mixin class meant to be used with Selector.
    # The methods access Selector attributes (._root, .parent, .attrib, .tag, etc.)
    # through self, which will be a Selector instance at runtime.

    def _is_text_node(self, element):
        # Assuming _is_text_node is a method of the Selector class
        return element.is_text_node()

    def _get_id(self, element):
        # Assuming _get_id is a method of the Selector class
        return element.attrib.get("id")

    def _get_tag(self, element):
        # Assuming _get_tag is a method of the Selector class
        return element.tag

    def _get_children(self, element):
        # Assuming _get_children is a method of the Selector class
        return element.children

    def _get_root(self, element):
        # Assuming _get_root is a method of the Selector class
        return element._root

    def _general_selection(self, selection: str = "css", full_path: bool = False) -> str:
        """Generate a selector for the current element.
        :return: A string of the generated selector.
        """
        if self._is_text_node(self):
            return ""

        selectorPath = []
        target = self
        css = selection.lower() == "css"
        while target is not None:
            if target.parent:
                if self._get_id(target):
                    # id is enough
                    if css:
                        part = f"#{self._get_id(target)}"
                    elif full_path:
                        part = f"*[@id='{self._get_id(target)}']"
                    else:
                        part = f"[@id='{self._get_id(target)}']"
                    selectorPath.append(part)
                    if not full_path:
                        return " > ".join(reversed(selectorPath)) if css else "//*" + "/".join(reversed(selectorPath))
                else:
                    part = f"{self._get_tag(target)}"
                    # We won't use classes anymore because I some websites share exact classes between elements
                    # classes = target.attrib.get('class', '').split()
                    # if classes and css:
                    #     part += f".{'.'.join(classes)}"
                    # else:
                    counter = {}
                    position = 1
                    for child in self._get_children(target.parent):
                        counter.setdefault(child.tag, 0)
                        counter[child.tag] += 1
                        if self._get_root(child) == self._get_root(target):
                            position = counter[child.tag]

                    if counter[target.tag] > 1:
                        part += f":nth-of-type({position})" if css else f"[{position}]"

                    selectorPath.append(part)
                target = target.parent
                if target is None or target.tag == "html":
                    return " > ".join(reversed(selectorPath)) if css else "//" + "/".join(reversed(selectorPath))
            else:
                break

        return " > ".join(reversed(selectorPath)) if css else "//" + "/".join(reversed(selectorPath))

    @property
    def generate_css_selector(self) -> str:
        """Generate a CSS selector for the current element
        :return: A string of the generated selector.
        """
        return self._general_selection()

    @property
    def generate_full_css_selector(self) -> str:
        """Generate a complete CSS selector for the current element
        :return: A string of the generated selector.
        """
        return self._general_selection(full_path=True)

    @property
    def generate_xpath_selector(self) -> str:
        """Generate an XPath selector for the current element
        :return: A string of the generated selector.
        """
        return self._general_selection("xpath")

    @property
    def generate_full_xpath_selector(self) -> str:
        """Generate a complete XPath selector for the current element
        :return: A string of the generated selector.
        """
        return self._general_selection("xpath", full_path=True)
