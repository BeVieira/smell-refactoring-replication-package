def _trim_outer_blank_rows(rows: list[list[str]]) -> None:
    """Remove empty rows from the beginning and end, and immediately after the header. This operation is performed in-place."""
    start = _find_first_non_blank_row(rows)
    if start == len(rows):
        rows.clear()
        return

    header_index = start
    start = _find_next_non_blank_row(rows, start + 1)
    end = _find_last_non_blank_row(rows)

    _remove_blank_rows(rows, header_index + 1, start)
    _remove_blank_rows(rows, 0, header_index)
    _remove_blank_rows(rows, end, len(rows))


def _find_first_non_blank_row(rows: list[list[str]]) -> int:
    start = 0
    while start < len(rows) and not rows[start]:
        start += 1
    return start


def _find_next_non_blank_row(rows: list[list[str]], start: int) -> int:
    while start < len(rows) and not rows[start]:
        start += 1
    return start


def _find_last_non_blank_row(rows: list[list[str]]) -> int:
    end = len(rows)
    while end > 0 and not rows[end - 1]:
        end -= 1
    return end


def _remove_blank_rows(rows: list[list[str]], start: int, end: int) -> None:
    del rows[start:end]
