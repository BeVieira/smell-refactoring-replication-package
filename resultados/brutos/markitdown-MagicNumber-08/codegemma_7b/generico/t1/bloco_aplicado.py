    def extract_cells(info: dict) -> list[str]:
        cells = [""] * num_cols  # Initialize cells with empty strings

        for word in info["words"]:
            word_x = word["x0"]

            # Find the column based on word's x-coordinate
            for col_idx in range(num_cols):
                col_start, col_end = global_columns[col_idx], global_columns[col_idx + 1]
                if col_start <= word_x < col_end:
                    assigned_col = col_idx
                    break

            # Append word to the corresponding cell
            if cells[assigned_col]:
                cells[assigned_col] += " " + word["text"]
            else:
                cells[assigned_col] = word["text"]

        return cells
