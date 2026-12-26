def _escape_table_cell(value: str) -> str:
    """Escape a CSV value so it is safe inside a Markdown table cell."""

    def escape_pipes(match):
        return match.group(1) * 2 + r"\|"

    value = _PIPE_ESCAPE_RE.sub(escape_pipes, value)
    value = value.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
    return value
