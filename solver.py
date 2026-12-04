import copy
from utils import time_it


class SudokuSolver:
    def __init__(self, board):
        self.board = board

    def find_empty(self):
        empty_cells = [(r, c) for r in range(9) for c in range(9) if self.board.grid[r][c] == 0]
        empty_cells.sort(key=lambda cell: cell[0])
        return empty_cells[0] if empty_cells else None

    def is_valid(self, num, pos):
        if num in self.board.grid[pos[0]]:
            return False
        if num in [self.board.grid[i][pos[1]] for i in range(9)]:
            return False
        box_x, box_y = pos[1] // 3, pos[0] // 3
        for i in range(box_y * 3, box_y * 3 + 3):
            for j in range(box_x * 3, box_x * 3 + 3):
                if self.board.grid[i][j] == num:
                    return False
        return True

    def solve_generator(self):
        empty = self.find_empty()
        if not empty:
            yield True
            return

        row, col = empty
        for i in range(1, 10):
            if self.is_valid(i, (row, col)):
                self.board.grid[row][col] = i
                yield copy.deepcopy(self.board.grid)

                gen = self.solve_generator()
                try:
                    while True:
                        result = next(gen)
                        if result is True:
                            yield True
                            return
                        yield result
                except StopIteration:
                    pass

                self.board.grid[row][col] = 0
        yield False

    @time_it
    def solve_instant(self):
        gen = self.solve_generator()
        for state in gen:
            if state is True:
                return True
        return False