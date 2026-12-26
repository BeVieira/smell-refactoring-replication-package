def _trim_outer_blank_rows(rows: list[list[str]]) -> None:
    """Remove empty rows from the beginning and end, and immediately after the header. This operation is performed in-place."""

    # Find the first non-empty row.
    start = 0
    while start < len(rows) and not rows[start]:
        start += 1

    # Find the last non-empty row.
    end = len(rows) - 1
    while end > start and not rows[end]:
        end -= 1

    # Remove empty rows before and after the header.
    rows[:] = rows[start:end + 1]
