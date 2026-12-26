    from typing import Union, Iterable, List
    import re
    from itertools import chain
    from textwrap import wrap

    class TextHandler:
        def __init__(self, text: str):
            self.text = text

        def __iter__(self):
            yield from wrap(self.text, width=1)

    def _is_iterable(item):
        try:
            iter(item)
            return True
        except TypeError:
            return False

    def _replace_entities(text: str) -> str:
        # Replace character entity references by their corresponding character
        entities = {
            '&amp;': '&',
            '&lt;': '<',
            '&gt;': '>',
            '&quot;': '"',
            '&apos;': "'"
        }
        return text.translate(str.maketrans(''.join(entities.keys()), ''.join(entities.values())))

    def re(
        self,
        regex: Union[str, re.Pattern],
        replace_entities: bool = True,
        clean_match: bool = False,
        case_sensitive: bool = True,
        check_match: bool = False,
    ) -> Union["TextHandlers", bool]:
        regex = re.compile(regex, re.UNICODE if case_sensitive else re.UNICODE | re.IGNORECASE)
        input_text = self.clean() if clean_match else self
        results = regex.findall(input_text)

        if check_match:
            return bool(results)

        if all(_is_iterable(res) for res in results):
            results = list(chain.from_iterable(results))

        if not replace_entities:
            return TextHandlers(results)

        return TextHandlers([TextHandler(_replace_entities(s)) for s in results])
