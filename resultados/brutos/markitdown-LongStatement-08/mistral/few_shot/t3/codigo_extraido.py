def _escape_table_cell(value: str) -> str:
    escape_re = re.compile(r'([|]\s|\s[|])')
    escape_re_sub = escape_re.sub

    def double_escape(match):
        return match.group(0) * 2 + r"\|"

    escaped_value = escape_re_sub(double_escape, value)
    escaped_value = escaped_value.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
    return escaped_value
