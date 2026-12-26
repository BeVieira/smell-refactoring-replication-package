def _escape_table_cell(value: str) -> str:
    escape_re = re.compile(r'(\||\r\n|\n|\r)')
    return escape_re.sub(lambda m: m.group(1) * 2 + r"\|", value).replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
