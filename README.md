Sudoku Solver

A modular Python application for generating, playing, and solving Sudoku puzzles. Built with a clean separation between game logic, 
puzzle generation, backtracking solving algorithms, custom error handling, and an interactive graphical user interface with persistent 
leaderboard tracking.

Features:

- Interactive GUI (`sudokuGui.py`): Provides a visual 9×9 Sudoku grid for playing puzzles, inputting numbers, and triggering automated
  solutions.
- Automated Sudoku Solver (`solver.py`): Solves valid Sudoku boards programmatically using constraint checking and backtracking.
- Puzzle Generator (`sudokuGenerator.py`): Dynamically generates playable Sudoku boards with unique solutions.
- Board State & Validation (`board.py`, `exceptions.py`): Encapsulates grid representation, row/column/subgrid validation rules, and
  custom exceptions for invalid moves or unsolvable states.
- Leaderboard Persistence (`leaderboard.json`): Stores and retrieves player records and completion times locally in JSON format.
