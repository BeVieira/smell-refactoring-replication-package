    def _compile_regex(regex: str, case_sensitive: bool) -> Pattern:
        return re.compile(regex, UNICODE if case_sensitive else UNICODE | IGNORECASE)

    def re(
            self,
            regex: Union[str, Pattern],
            replace_entities: bool = True,
            clean_match: bool = False,
            case_sensitive: bool = True,
            check_match: bool = False,
        ) -> Union["TextHandlers", bool]:
        regex = _compile_regex(regex, case_sensitive) if isinstance(regex, str) else regex

        input_text = self.clean() if clean_match else self
        results = regex.findall(input_text)
        if check_match:
            return bool(results)

        if all(_is_iterable(res) for res in results):
            results = list(flatten(results))

        if not replace_entities:
            return TextHandlers([TextHandler(string) for string in results])

        return TextHandlers([TextHandler(_replace_entities(s)) for s in results])
