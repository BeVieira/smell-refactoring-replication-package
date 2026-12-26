def _trim_outer_blank_rows(rows: list[list[str]]) -> None:
    blank_run_start = next((i for i, row in enumerate(rows) if not row), None)
    if blank_run_start is None:
        return

    header_index = blank_run_start
    rows = rows[header_index:]

    blank_run_end = next((i for i in range(1, len(rows)) if not rows[i]), len(rows))
    rows = rows[:blank_run_end]

    if header_index:
        rows = rows[1:]
