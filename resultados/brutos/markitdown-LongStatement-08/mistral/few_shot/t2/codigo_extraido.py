def _escape_table_cell(value: str) -> str:
    escape_re = re.compile(r'([|]\s|\s[|])')
    return escape_re.sub(lambda m: m.group(0) * 2 + r"\|", value).replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
