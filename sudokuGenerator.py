import random
import copy
from solver import SudokuSolver
from board import SudokuBoard


class SudokuGenerator:
    def __init__(self):
        self.grid = [[0 for _ in range(9)] for _ in range(9)]

    def generate_full_board(self):
        first_row = list(range(1, 10))
        random.shuffle(first_row)
        self.grid[0] = first_row

        board_obj = SudokuBoard(self.grid)
        solver = SudokuSolver(board_obj)
        solver.solve_instant()

        self.grid = board_obj.grid
        return self.grid

    def create_puzzle(self, difficulty=40):
        solved_board = copy.deepcopy(self.generate_full_board())
        puzzle_board = copy.deepcopy(solved_board)

        cells = [(r, c) for r in range(9) for c in range(9)]
        random.shuffle(cells)

        for i in range(difficulty):
            r, c = cells[i]
            puzzle_board[r][c] = 0

        return puzzle_board, solved_board