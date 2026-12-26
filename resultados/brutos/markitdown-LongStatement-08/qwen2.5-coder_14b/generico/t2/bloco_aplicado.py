import re

def _escape_table_cell(value: str) -> str:
    r"""Escape a CSV value so it is safe inside a Markdown table cell.

    A pipe is a column separator, so it must be escaped.
    Line breaks would end the row early, so they collapse to a single space.
    """
    def escape_pipe(match):
        return match.group(1) * 2 + r"\|"

    value = re.sub(r"(\|)", escape_pipe, value)
    value = re.sub(r"[\r\n]+", " ", value)
    return value
