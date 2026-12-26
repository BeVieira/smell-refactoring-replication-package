    LAST_COLUMN_OFFSET = 20

    def extract_cells(info: dict) -> list[str]:
        cells: list[str] = ["" for _ in range(num_cols)]
        for word in info["words"]:
            word_x = word["x0"]
            assigned_col = find_appropriate_column(word_x, num_cols)
            cells[assigned_col] = handle_cell_content(cells[assigned_col], word["text"])
        return cells

    def find_appropriate_column(word_x: int, num_cols: int) -> int:
        for col_idx in range(num_cols - 1):
            col_end = global_columns[col_idx + 1]
            if word_x < col_end - LAST_COLUMN_OFFSET:
                return col_idx
        return num_cols - 1

    def handle_cell_content(existing_content: str, new_content: str) -> str:
        if existing_content:
            return existing_content + " " + new_content
        return new_content
