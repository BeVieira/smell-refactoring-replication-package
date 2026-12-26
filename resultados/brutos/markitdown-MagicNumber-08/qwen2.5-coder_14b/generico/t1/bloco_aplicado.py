    def extract_cells(info: dict) -> list[str]:
        def find_column(word_x: float) -> int:
            for col_idx in range(num_cols - 1):
                col_end = global_columns[col_idx + 1]
                if word_x < col_end - 20:
                    return col_idx
            return num_cols - 1

        cells: list[str] = ["" for _ in range(num_cols)]
        for word in info["words"]:
            word_x = word["x0"]
            assigned_col = find_column(word_x)
            cells[assigned_col] = (cells[assigned_col] + " " + word["text"]).strip()
        return cells
