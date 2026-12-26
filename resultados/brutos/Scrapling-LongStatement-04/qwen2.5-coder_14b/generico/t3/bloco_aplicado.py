    import re
    from typing import Union, Pattern, Iterable
    from functools import reduce

    class TextHandler:
        def __init__(self, text: str):
            self.text = text

        def __repr__(self):
            return f"TextHandler({self.text})"

    class TextHandlers:
        def __init__(self, handlers: Iterable[TextHandler]):
            self.handlers = list(handlers)

        def __repr__(self):
            return f"TextHandlers({self.handlers})"

    def _is_iterable(obj):
        try:
            iter(obj)
            return True
        except TypeError:
            return False

    def _replace_entities(text: str) -> str:
        # Placeholder for entity replacement logic
        return text

    def _flatten(iterable: Iterable) -> list:
        return reduce(lambda acc, x: acc + (x if _is_iterable(x) else [x]), iterable, [])

    def _compile_regex(regex: str, case_sensitive: bool) -> Pattern:
        flags = re.UNICODE
        if not case_sensitive:
            flags |= re.IGNORECASE
        return re.compile(regex, flags=flags)

    def re(
        self,
        regex: str | Pattern,
        replace_entities: bool = True,
        clean_match: bool = False,
        case_sensitive: bool = True,
        check_match: bool = False,
    ) -> Union["TextHandlers", bool]:
        """Apply the given regex to the current text and return a list of strings with the matches.

        :param regex: Can be either a compiled regular expression or a string.
        :param replace_entities: If enabled character entity references are replaced by their corresponding character
        :param clean_match: If enabled, this will ignore all whitespaces and consecutive spaces while matching
        :param case_sensitive: If disabled, function will set the regex to ignore the letters-case while compiling it
        :param check_match: Used to quickly check if this regex matches or not without any operations on the results

        """
        if isinstance(regex, str):
            regex = _compile_regex(regex, case_sensitive)

        input_text = self.clean() if clean_match else self
        results = regex.findall(input_text)
        if check_match:
            return bool(results)

        if all(_is_iterable(res) for res in results):
            results = _flatten(results)

        if not replace_entities:
            return TextHandlers([TextHandler(string) for string in results])

        return TextHandlers([TextHandler(_replace_entities(s)) for s in results])
