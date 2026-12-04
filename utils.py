import time
import re
from exceptions import InvalidSudokuError


def time_it(func):
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        print(f"\n[Execution time: {(end_time - start_time) * 1000:.2f} ms]")
        return result

    return wrapper


def parse_board_string(board_str: str) -> list:
    pattern = re.compile(r'[1-9\.]')
    matches = pattern.findall(board_str)

    if len(matches) != 81:
        raise InvalidSudokuError(f"A Sudoku board must have exactly 81 cells. Found {len(matches)}.")

    flat_list = [int(m) if m != '.' else 0 for m in matches]
    return [flat_list[i:i + 9] for i in range(0, 81, 9)]