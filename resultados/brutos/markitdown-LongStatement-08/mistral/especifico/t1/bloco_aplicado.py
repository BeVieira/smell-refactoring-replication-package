def _PIPE_ESCAPE_RE(value: str) -> str:
    escape_re = re.compile(r'(\|)')

    def escape_pipe(match):
        return match.group(1) * 2 + r"\|"

    value = escape_re.sub(escape_pipe, value)

    line_break_re = re.compile(r'(\r\n|\n|\r)')

    def collapse_line_break(match):
        return " "

    value = line_break_re.sub(collapse_line_break, value)

    return value

def _escape_table_cell(value: str) -> str:
    return _PIPE_ESCAPE_RE(value)
