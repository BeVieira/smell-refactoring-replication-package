    def re(
        self,
        regex,
        replace_entities=True,
        clean_match=False,
        case_sensitive=True,
        check_match=False,
    ):
        regex_compiled = (
            re_compile(regex, UNICODE) if case_sensitive else re_compile(regex, flags=UNICODE | IGNORECASE)
        )

        input_text = self.clean() if clean_match else self
        results = regex_compiled.findall(input_text)

        if check_match:
            return bool(results)

        if all(_is_iterable(res) for res in results):
            results = list(flatten(results))

        if not replace_entities:
            return TextHandlers([TextHandler(string) for string in results])

        return TextHandlers([TextHandler(_replace_entities(s)) for s in results])
