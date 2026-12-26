def _extract_tables_from_words(page: Any) -> list[list[list[str]]]:
    """
    Extract tables from a PDF page by analyzing word positions.
    This handles borderless tables where words are aligned in columns.
    """

    words = page.extract_words(keep_blank_chars=True, x_tolerance=3, y_tolerance=3)
    if not words:
        return []

    # Group words by their Y position (rows)
    rows_by_y = {round(word["top"] / 5) * 5: [] for word in words}
    for word in words:
        rows_by_y[round(word["top"] / 5) * 5].append(word)

    # Find potential column boundaries by analyzing x positions across all rows
    all_x_positions = [word["x0"] for row in rows_by_y.values() for word in row]
    if not all_x_positions:
        return []

    column_starts = sorted(set(all_x_positions))[::2]

    # Find rows that span multiple columns (potential table rows)
    table_rows = []
    for y_key in sorted(rows_by_y.keys()):
        words_in_row = sorted(rows_by_y[y_key], key=lambda w: w["x0"])

        row_data = [""] * len(column_starts)
        for word in words_in_row:
            best_col = min(range(len(column_starts)), key=lambda i: abs(word["x0"] - column_starts[i]))
            row_data[best_col] += " " + word["text"]

        if sum(1 for cell in row_data if cell.strip()) >= 2:
            table_rows.append(row_data)

    # Validate table quality
    if len(table_rows) < 3 or sum(len(cell.strip()) > 30 for row in table_rows for cell in row) / sum(1 for row in table_rows for cell in row) > 0.3:
        return []

    return [table_rows]
