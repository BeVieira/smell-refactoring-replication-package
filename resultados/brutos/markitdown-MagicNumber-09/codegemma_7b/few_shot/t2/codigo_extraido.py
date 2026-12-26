TABLE_MIN_ROWS = 3
CELL_MAX_LENGTH = 30
LONG_CELL_RATIO_THRESHOLD = 0.3


def _extract_tables_from_words(page: Any) -> list[list[list[str]]]:
    """
    Extract tables from a PDF page by analyzing word positions.
    This handles borderless tables where words are aligned in columns.

    This function is designed for structured tabular data (like invoices),
    not for multi-column text layouts in scientific documents.
    """
    words = page.extract_words(keep_blank_chars=True, x_tolerance=3, y_tolerance=3)
    if not words:
        return []

    # ... (remaining code)

    # Validate table quality
    if len(table_rows) < TABLE_MIN_ROWS:
        return []

    long_cell_count = 0
    total_cell_count = 0
    for row in table_rows:
        for cell in row:
            if cell.strip():
                total_cell_count += 1
                if len(cell.strip()) > CELL_MAX_LENGTH:
                    long_cell_count += 1

    if total_cell_count > 0 and long_cell_count / total_cell_count > LONG_CELL_RATIO_THRESHOLD:
        return []

    return [table_rows]

