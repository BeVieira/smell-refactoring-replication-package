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
            regex = self._compile_regex(regex, case_sensitive)

        input_text = self._get_input_text(clean_match)
        results = regex.findall(input_text)
        if check_match:
            return bool(results)

        results = self._flatten_results(results)
        results = self._replace_entities_in_results(results, replace_entities)

        return TextHandlers([TextHandler(s) for s in results])

    def _compile_regex(self, regex: str, case_sensitive: bool) -> Pattern:
        flags = UNICODE
        if not case_sensitive:
            flags |= IGNORECASE
        return re_compile(regex, flags)

    def _get_input_text(self, clean_match: bool) -> str:
        return self.clean() if clean_match else self

    def _flatten_results(self, results: List[Any]) -> List[Any]:
        if all(_is_iterable(res) for res in results):
            return flatten(results)
        return results

    def _replace_entities_in_results(self, results: List[str], replace_entities: bool) -> List[str]:
        if not replace_entities:
            return results
        return [_replace_entities(s) for s in results]
