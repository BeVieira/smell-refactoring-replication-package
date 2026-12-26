TABLE_MIN_COLUMNS = 3
TABLE_MAX_COLUMNS = 10
CELL_THRESHOLD = 0.3
CELL_SPACING_TOLERANCE = 20
ROW_MIN_LENGTH = 2

def _extract_tables_from_words(page: Any) -> list[list[str]]:
    words = page.extract_words(keep_blank_chars=True, x_tolerance=CELL_SPACING_TOLERANCE, y_tolerance=CELL_SPACING_TOLERANCE)

    if not words:
        return []

    rows_by_y = {}
    for word in words:
        y_key = round(word["top"] / FIVE) * FIVE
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

    if len(column_starts) < TABLE_MIN_COLUMNS or len(column_starts) > TABLE_MAX_COLUMNS:
        return []

    table_rows = []
    for y_key in sorted_y_keys:
        words_in_row = sorted(rows_by_y[y_key], key=lambda w: w["x0"])

        row_data = [""] * len(column_starts)
        for word in words_in_row:
            best_col = next((i for i, col_x in enumerate(column_starts) if abs(word["x0"] - col_x) < CELL_SPACING_TOLERANCE), None)
            if best_col is not None:
                row_data[best_col] = row_data[best_col].strip() + " " + word["text"]
                if len(row_data[best_col].strip()) > THIRTY:
                    return []
            else:
                for i, col in enumerate(row_data):
                    if col.strip():
                        row_data[i] = word["text"]
                        if len(row_data[i].strip()) > THIRTY:
                            return []

        if any(cell.strip() for cell in row_data) >= ROW_MIN_LENGTH:
            table_rows.append(row_data)

    if len(table_rows) < 3:
        return []

    long_cell_count = 0
    total_cell_count = 0
    for row in table_rows:
        total_cell_count += sum(1 for cell in row if cell.strip())
        long_cell_count += sum(1 for cell in row if len(cell.strip()) > THIRTY)

    if total_cell_count > 0 and long_cell_count / total_cell_count > CELL_THRESHOLD:
        return []

    return [[''.join(row) for row in table_rows] for table_rows in table_rows]
