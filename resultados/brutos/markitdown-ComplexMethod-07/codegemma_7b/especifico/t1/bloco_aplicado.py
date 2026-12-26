def _trim_outer_blank_rows(rows: list[list[str]]) -> None:
    """Remove empty rows from the beginning and end, and immediately after the header. This operation is performed in-place."""

    # Trim leading blank rows
    start = 0
    while start < len(rows) and not rows[start]:
        start += 1

    # Trim trailing blank rows
    end = len(rows)
    while end > start and not rows[end - 1]:
        end -= 1

    # Remove blank rows between header and data
    header_index = start
    start += 1
    while start < end and not rows[start]:
        start += 1

    # Remove each blank run at once, rather than shifting the list per row.
    del rows[end:]
    del rows[header_index + 1 : start]
    del rows[:header_index]
