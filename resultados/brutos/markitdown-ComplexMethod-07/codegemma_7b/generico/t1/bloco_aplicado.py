def trim_outer_blank_rows(rows: list[list[str]]) -> list[list[str]]:
    """Removes empty rows from the beginning and end, and immediately after the header."""
    start = 0
    while start < len(rows) and not rows[start]:
        start += 1

    if start == len(rows):
        return []

    header_index = start
    start += 1
    while start < len(rows) and not rows[start]:
        start += 1

    end = len(rows)
    while end > start and not rows[end - 1]:
        end -= 1

    return rows[header_index + 1 : start] + rows[end:]
