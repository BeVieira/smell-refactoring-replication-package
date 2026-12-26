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

        def get_selector_part(target: Any) -> str:
            if target.attrib.get("id"):
                return f"#{target.attrib['id']}" if selection.lower() == "css" else f"*[@id='{target.attrib['id']}']"
            else:
                tag = target.tag
                counter: Dict[str, int] = {}
                position = 1
                for child in target.parent.children:
                    counter.setdefault(child.tag, 0)
                    counter[child.tag] += 1
                    if child._root == target._root:
                        position = counter[child.tag]

                if counter[tag] > 1:
                    return f"{tag}:nth-of-type({position})" if selection.lower() == "css" else f"[{position}]"
                else:
                    return f"{tag}"

        selector_parts = []
        target = self
        while target is not None:
            if target.parent:
                selector_parts.append(get_selector_part(target))
                target = target.parent
            else:
                break

        return " > ".join(reversed(selector_parts)) if selection.lower() == "css" else "//" + "/".join(reversed(selector_parts))

    def generate_selector(self: Any, selection: str = "css", full_path: bool = False) -> str:
        """Generate a CSS or XPath selector for the current element
        :return: A string of the generated selector.
        """
        if selection.lower() in ("css", "xpath"):
            return self._general_selection(selection, full_path)
        else:
            raise ValueError("Invalid selection type.")
