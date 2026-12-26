WORD_TOLERANCE = 3
Y_TOLERANCE = 5
X_TOLERANCE_COL = 20
MAX_COLUMNS = 10
MIN_ROWS = 3
MAX_LONG_CELLS_RATIO = 0.3

def _extract_tables_from_words(page: Any) -> list[list[list[str]]]:
    words = page.extract_words(keep_blank_chars=True, x_tolerance=WORD_TOLERANCE, y_tolerance=Y_TOLERANCE)
    if not words:
        return []

    rows_by_y: dict[float, list[dict]] = {}
    for word in words:
        y_key = round_y(word["top"], Y_TOLERANCE)
        if y_key not in rows_by_y:
            rows_by_y[y_key] = []
        rows_by_y[y_key].append(word)

    sorted_y_keys = sorted(rows_by_y.keys())

    all_x_positions = [word["x0"] for word in words]

    if not all_x_positions:
        return []

    column_starts = cluster_x_positions(all_x_positions, X_TOLERANCE_COL)

    if len(column_starts) < 3 or len(column_starts) > MAX_COLUMNS:
        return []

    table_rows = []
    for y_key in sorted_y_keys:
        words_in_row = sorted(rows_by_y[y_key], key=lambda w: w["x0"])

        row_data = [""] * len(column_starts)
        for word in words_in_row:
            best_col = find_closest_column(column_starts, word["x0"])
            row_data[best_col] = word["text"]

        non_empty = count_non_empty_cells(row_data)
        if non_empty >= 2:
            table_rows.append(row_data)

    if len(table_rows) < MIN_ROWS:
        return []

    if has_long_cells(table_rows, MAX_LONG_CELLS_RATIO):
        return []

    return [table_rows]

def _get_magic_number(tolerance: int) -> int:
    return tolerance

def count_non_empty_cells(row_data: list[str]) -> int:
    return sum(1 for cell in row_data if cell.strip())

def find_closest_column(column_starts: list[float], x: float) -> int:
    best_col = 0
    min_dist = float("inf")
    for i, col_x in enumerate(column_starts):
        dist = abs(x - col_x)
        if dist < min_dist:
            min_dist = dist
            best_col = i
    return best_col

def cluster_x_positions(positions: list[float], tolerance: int) -> list[float]:
    positions.sort()
    clusters: list[list[float]] = []
    current_cluster: list[float] = []
    for pos in positions:
        if not current_cluster or pos - current_cluster[-1] > tolerance:
            clusters.append(current_cluster)
            current_cluster = [pos]
        else:
            current_cluster.append(pos)
    clusters.append(current_cluster)
    return [cluster for cluster in clusters if cluster]

def has_long_cells(table_rows: list[list[str]], max_long_cells_ratio: float) -> bool:
    total_cell_count = sum([len(row) for row in table_rows])
    long_cell_count = sum(1 for row in table_rows if has_long_cell(row) > total_cell_count * max_long_cells_ratio)
    return total_cell_count > 0 and long_cell_count > 0

def has_long_cell(row: list[str]) -> int:
    return sum(1 for cell in row if len(cell.strip()) > 30)

def round_y(y: float, tolerance: int) -> float:
    return round(y / _get_magic_number(tolerance)) * _get_magic_number(tolerance)
