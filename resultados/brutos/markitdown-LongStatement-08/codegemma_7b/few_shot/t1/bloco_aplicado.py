def _escape_table_cell(value: str) -> str:
    """Escape a CSV value so it is safe inside a Markdown table cell."""
    escaped_value = _PIPE_ESCAPE_RE.sub(lambda m: m.group(1) * 2 + r"\|", value)
    return escaped_value.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
