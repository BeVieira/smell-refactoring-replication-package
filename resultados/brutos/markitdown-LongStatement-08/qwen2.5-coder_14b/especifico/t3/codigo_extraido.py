def _escape_table_cell(value: str) -> str:
    r"""Escape a CSV value so it is safe inside a Markdown table cell.

    A pipe is a column separator, so it must be escaped.
    Line breaks would end the row early, so they collapse to a single space.
    """
    def escape_pipes(match):
        return match.group(1) * 2 + r"\|"

    value = _PIPE_ESCAPE_RE.sub(escape_pipes, value)
    value = _collapse_line_breaks(value)
    return value

def _collapse_line_breaks(value: str) -> str:
    return value.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
