def _trim_outer_blank_rows(rows: list[list[str]]) -> None:
    start, end = 0, len(rows)

    def find_next_nonempty(index: int) -> int:
        for i in range(index, len(rows)):
            if rows[i]:
                return i
        return len(rows)

    start = find_next_nonempty(start)

    if start == len(rows):
        rows.clear()
        return

    header_index = start
    start += 1
    end = find_next_nonempty(end)

    rows = rows[end:] + rows[:header_index] + rows[header_index + 1:end]
