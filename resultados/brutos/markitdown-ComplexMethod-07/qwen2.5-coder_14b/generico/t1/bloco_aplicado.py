def _trim_outer_blank_rows(rows: list[list[str]]) -> None:
    """Remove empty rows from the beginning and end, and immediately after the header. This operation is performed in-place."""
    
    def find_first_non_empty(start: int) -> int:
        while start < len(rows) and not rows[start]:
            start += 1
        return start

    def find_last_non_empty(end: int) -> int:
        while end > 0 and not rows[end - 1]:
            end -= 1
        return end

    start = find_first_non_empty(0)
    if start == len(rows):
        rows.clear()
        return

    header_index = start
    start = find_first_non_empty(start + 1)

    end = find_last_non_empty(len(rows))

    del rows[end:]
    del rows[header_index + 1 : start]
    del rows[:header_index]
