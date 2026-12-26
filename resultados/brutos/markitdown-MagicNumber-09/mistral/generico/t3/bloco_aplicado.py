class WordPosition:
    def __init__(self, x0, y, text):
        self.x0 = x0
        self.y = y
        self.text = text

    def __repr__(self):
        return f"WordPosition({self.x0}, {self.y}, '{self.text}')"

def _extract_tables_from_words(page):
    words = page.extract_words(keep_blank_chars=True, x_tolerance=3, y_tolerance=3)

    if not words:
        return []

    rows_by_y = group_by_y(words)
    sorted_y_keys = sorted(rows_by_y.keys())

    column_starts = find_column_starts(all_x_positions(words))

    if len(column_starts) < 3 or len(column_starts) > 10:
        return []

    table_rows = []
    for y_key in sorted_y_keys:
        words_in_row = sorted(rows_by_y[y_key], key=lambda w: w.x0)
        row_data = assign_words_to_columns(words_in_row, column_starts)
        if has_content_in_multiple_columns(row_data):
            table_rows.append(row_data)

    validate_table_quality(table_rows)
    return [table_rows]

def group_by_y(words: List[WordPosition]):
    y_tolerance = 5
    rows_by_y: Dict[float, List[WordPosition]] = {}

    def add_word_to_row(row, word):
        row.append(word)

    def create_new_row(y_key):
        rows_by_y[y_key] = [WordPosition(*w) for w in words]

    for word in words:
        y_key = round(word.y / y_tolerance) * y_tolerance
        row = rows_by_y.get(y_key)
        if row:
            add_word_to_row(row, word)
        else:
            create_new_row(y_key)
    return rows_by_y

def all_x_positions(words: List[WordPosition]):
    all_x_positions = [w.x0 for w in words]
    return all_x_positions

def find_column_starts(all_x_positions: List[float]):
    all_x_positions.sort()
    x_tolerance_col = 20
    column_starts: List[float] = []

    def append_column_start(col_x):
        column_starts.append(col_x)

    def check_column_start(x):
        if not column_starts or x - column_starts[-1] > x_tolerance_col:
            append_column_start(x)

    for x in all_x_positions:
        check_column_start(x)
    return column_starts

def assign_words_to_columns(words_in_row: List[WordPosition], column_starts: List[float]):
    row_data = [""] * len(column_starts)

    def assign_word_to_column(word, best_col):
        row_data[best_col] = word.text

    def find_closest_column(word, column_starts):
        best_col = 0
        min_dist = float("inf")
        for i, col_x in enumerate(column_starts):
            dist = abs(word.x0 - col_x)
            if dist < min_dist:
                min_dist = dist
                best_col = i
        return best_col

    for word in words_in_row:
        best_col = find_closest_column(word, column_starts)
        assign_word_to_column(word, best_col)
    return row_data

def find_closest_column(word: WordPosition, column_starts: List[float]):
    best_col = 0
    min_dist = float("inf")
    for i, col_x in enumerate(column_starts):
        dist = abs(word.x0 - col_x)
        if dist < min_dist:
            min_dist = dist
            best_col = i
    return best_col

def has_content_in_multiple_columns(row_data: List[str]):
    non_empty = sum(1 for cell in row_data if cell.strip())
    return non_empty >= 2

def validate_table_quality(table_rows: List[List[str]]):
    if len(table_rows) < 3:
        return []

    long_cell_count = 0
    total_cell_count = 0
    for row in table_rows:
        for cell in row:
            if cell.strip():
                total_cell_count += 1
                if len(cell.strip()) > 30:
                    long_cell_count += 1

    if total_cell_count > 0 and long_cell_count / total_cell_count > 0.3:
        return []
