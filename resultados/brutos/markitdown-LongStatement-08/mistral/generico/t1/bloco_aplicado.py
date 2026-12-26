import re

ESCAPE_PIPE_RE = re.compile(r'(\|)')

def _escape_pipe(match):
    return match.group(1) * 2 + r"\|"

def _escape_line_break(value):
    return value.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")

def _escape_table_cell(value: str) -> str:
    value = ESCAPE_PIPE_RE.sub(_escape_pipe, value)
    return _escape_line_break(value)
