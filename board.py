from exceptions import InvalidSudokuError


class SudokuBoard(object):
    def __init__(self, grid: list):
        self.grid = grid
        self.validate_initial_board()

    def validate_initial_board(self):
        for i in range(9):
            row = [x for x in self.grid[i] if x != 0]
            col = [self.grid[j][i] for j in range(9) if self.grid[j][i] != 0]

            if len(row) != len(set(row)) or len(col) != len(set(col)):
                raise InvalidSudokuError("Invalid Board: Duplicate numbers found in a row or column.")

        for box_row in range(3):
            for box_col in range(3):
                box = [
                    self.grid[r][c]
                    for r in range(box_row * 3, box_row * 3 + 3)
                    for c in range(box_col * 3, box_col * 3 + 3)
                    if self.grid[r][c] != 0
                ]
                if len(box) != len(set(box)):
                    return InvalidSudokuError("Invalid Board: Duplicate numbers found in a 3x3 box.")

    def print_board(self):
        for i, row in enumerate(self.grid):
            if i % 3 == 0:
                print()
            row_str = ""
            for j, val in enumerate(row):
                if j % 3 == 0 and j != 0:
                    row_str += "| "
                row_str += str(val) + " " if val != 0 else ". "
            print(row_str)