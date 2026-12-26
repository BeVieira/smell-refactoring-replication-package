def _escape_table_cell(value: str) -> str:
    """Escape a CSV value for Markdown table cells."""
    value = value.replace("|", r"\|")
    value = value.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
    return value
