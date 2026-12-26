    def extract_cells(info: dict) -> list[str]:
        num_cols, global_columns = info["num_cols"], info["global_columns"]
        cells = ["" for _ in range(num_cols)]

        def find_column(x: int, column_starts=global_columns[:-1]):
            for col_idx, col_start in enumerate(column_starts):
                col_end = global_columns[col_idx + 1]
                if x < col_end:
                    return col_idx
            return num_cols - 1

        for word in info["words"]:
            word_x = word["x0"]
            assigned_col = find_column(word_x)
            cells[assigned_col] = cells[assigned_col].rstrip() + " " + word["text"] if cells[assigned_col] else word["text"]
        return cells
