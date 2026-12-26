def _extract_tables_from_words(page: Any) -> list[list[str]]:
    words = page.extract_words(keep_blank_chars=True, x_tolerance=3, y_tolerance=3)

    if not words:
        return []

    rows_by_y = {}
    for word in words:
        y_key = round(word["top"] / 5) * 5
        rows_by_y.setdefault(y_key, [])
        rows_by_y[y_key].append(word)

    sorted_y_keys = sorted(rows_by_y.keys())

    all_x_positions = []
    for words_in_row in rows_by_y.values():
        for word in words_in_row:
            all_x_positions.append(word["x0"])

    if not all_x_positions:
        return []

    column_starts = sorted(set(all_x_positions))

    if len(column_starts) < 3 or len(column_starts) > 10:
        return []

    table_rows = []
    for y_key in sorted_y_keys:
        words_in_row = sorted(rows_by_y[y_key], key=lambda w: w["x0"])

        row_data = [""] * len(column_starts)
        for word in words_in_row:
            best_col = next((i for i, col_x in enumerate(column_starts) if abs(word["x0"] - col_x) < 20), None)
            if best_col is not None:
                row_data[best_col] = row_data[best_col].strip() + " " + word["text"]
                if len(row_data[best_col].strip()) > 30:
                    return []
            else:
                for i, col in enumerate(row_data):
                    if col.strip():
                        row_data[i] = word["text"]
                        if len(row_data[i].strip()) > 30:
                            return []

        if any(cell.strip() for cell in row_data) >= 2:
            table_rows.append(row_data)

    if len(table_rows) < 3:
        return []

    long_cell_count = 0
    total_cell_count = 0
    for row in table_rows:
        total_cell_count += sum(1 for cell in row if cell.strip())
        long_cell_count += sum(1 for cell in row if len(cell.strip()) > 30)

    if total_cell_count > 0 and long_cell_count / total_cell_count > 0.3:
        return []

    return [[''.join(row) for row in table_rows] for table_rows in table_rows]
