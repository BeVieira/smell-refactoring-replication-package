def _trim_outer_blank_rows(rows: list[list[str]]) -> None:
    _remove_empty_runs(rows, start=0, end=len(rows))
    _remove_empty_runs(rows, start=len(rows), end=None)

def _remove_empty_runs(rows: list[list[str]], start: int, end: int | None = None) -> None:
    if end is None:
        end = len(rows)

    while start < end and not rows[start]:
        start += 1

    if start == end:
        return

    if start < end:
        del rows[start:end]
    else:
        del rows[start:]

