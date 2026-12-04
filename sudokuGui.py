import tkinter as tk
from tkinter import messagebox
import time
import random
import json
import os

from sudokuGenerator import SudokuGenerator
from board import SudokuBoard
from solver import SudokuSolver
from utils import parse_board_string
from exceptions import InvalidSudokuError


class LeaderboardFrame(tk.Frame):
    def __init__(self, parent, go_back_callback):
        super().__init__(parent, bg="#cd6090")
        self.go_back = go_back_callback
        self.build_ui()

    def build_ui(self):
        tk.Label(self, text="LEADERBOARD", font=("Helvetica", 28, "bold"), bg="#cd6090", fg="white").pack(pady=30)

        list_frame = tk.Frame(self, bg="#cd6090")
        list_frame.pack(fill="both", expand=True, padx=40)

        tk.Label(list_frame, text="Name", font=("Helvetica", 14, "bold"), bg="#cd6090", fg="gold").grid(row=0, column=0,
                                                                                                        padx=10, pady=5,
                                                                                                        sticky="w")
        tk.Label(list_frame, text="Time", font=("Helvetica", 14, "bold"), bg="#cd6090", fg="gold").grid(row=0, column=1,
                                                                                                        padx=10, pady=5)
        tk.Label(list_frame, text="Mistakes", font=("Helvetica", 14, "bold"), bg="#cd6090", fg="gold").grid(row=0,
                                                                                                            column=2,
                                                                                                            padx=10,
                                                                                                            pady=5)

        data = []
        if os.path.exists("leaderboard.json"):
            with open("leaderboard.json", "r") as file:
                try:
                    data = json.load(file)
                except json.JSONDecodeError:
                    pass

        data.sort(key=lambda x: (x.get("time", "99:99"), x.get("mistakes", 3)))

        for i, entry in enumerate(data[:10]):
            tk.Label(list_frame, text=entry.get("name", "Unknown"), font=("Helvetica", 12), bg="#cd6090",
                     fg="white").grid(row=i + 1, column=0, padx=10, pady=2, sticky="w")
            tk.Label(list_frame, text=entry.get("time", "00:00"), font=("Helvetica", 12), bg="#cd6090",
                     fg="white").grid(row=i + 1, column=1, padx=10, pady=2)
            tk.Label(list_frame, text=str(entry.get("mistakes", 0)), font=("Helvetica", 12), bg="#cd6090",
                     fg="white").grid(row=i + 1, column=2, padx=10, pady=2)

        tk.Button(self, text="Back to Menu", font=("Helvetica", 14), bg="#e74c3c", bd=0, highlightthickness=0,
                  highlightbackground="#cd6090", command=self.go_back).pack(pady=30)


class SolveCustomFrame(tk.Frame):
    def __init__(self, parent, go_back_callback):
        super().__init__(parent, bg="#cd6090")
        self.go_back = go_back_callback
        self.cells = {}
        self.build_ui()

        self.update_idletasks()
        self.focus_set()

    def validate_input(self, P):
        if P == "": return True
        if P.isdigit() and len(P) == 1 and P != '0': return True
        return False

    def build_ui(self):
        tk.Label(self, text="AUTO-SOLVE", font=("Helvetica", 28, "bold"), bg="#cd6090", fg="white").pack(pady=(20, 5))
        tk.Label(self, text="Type numbers or paste a puzzle string", font=("Helvetica", 14), bg="#cd6090",
                 fg="#ecf0f1").pack(pady=(0, 10))

        grid_frame = tk.Frame(self, bg="black", bd=2)
        grid_frame.pack(pady=5)
        vcmd = (self.register(self.validate_input), '%P')

        for row in range(9):
            for col in range(9):
                padx = (1, 3) if col % 3 == 2 and col != 8 else (1, 1)
                pady = (1, 3) if row % 3 == 2 and row != 8 else (1, 1)

                cell = tk.Entry(
                    grid_frame, width=2, font=("Helvetica", 24, "bold"), justify="center",
                    bd=0, bg="#ecf0f1", fg="#2c3e50", highlightthickness=0,
                    validate="key", validatecommand=vcmd
                )
                cell.grid(row=row, column=col, padx=padx, pady=pady, ipady=5)
                self.cells[(row, col)] = cell

        string_frame = tk.Frame(self, bg="#cd6090")
        string_frame.pack(pady=15)

        self.string_entry = tk.Entry(string_frame, font=("Helvetica", 14), width=22)
        self.string_entry.pack(side="left", padx=5)

        tk.Button(string_frame, text="Load String", font=("Helvetica", 14), bg="#3498db", bd=0, highlightthickness=0,
                  highlightbackground="#cd6090", command=self.load_string).pack(side="left", padx=5)

        btn_frame = tk.Frame(self, bg="#cd6090")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Solve!", font=("Helvetica", 16, "bold"), bg="#2ecc71", bd=0, highlightthickness=0,
                  highlightbackground="#cd6090", width=10, command=self.solve_board).pack(side="left", padx=10)
        tk.Button(btn_frame, text="Clear", font=("Helvetica", 16), bg="#f1c40f", bd=0, highlightthickness=0,
                  highlightbackground="#cd6090", width=8, command=self.clear_board).pack(side="left", padx=10)
        tk.Button(btn_frame, text="Menu", font=("Helvetica", 16), bg="#e74c3c", bd=0, highlightthickness=0,
                  highlightbackground="#cd6090", width=8, command=self.go_back).pack(side="left", padx=10)

    def clear_board(self):
        for r in range(9):
            for c in range(9):
                self.cells[(r, c)].config(fg="#2c3e50")
                self.cells[(r, c)].delete(0, 'end')
        self.string_entry.delete(0, 'end')

    def load_string(self):
        board_str = self.string_entry.get()
        try:
            grid = parse_board_string(board_str)
            self.clear_board()
            for r in range(9):
                for c in range(9):
                    val = grid[r][c]
                    if val != 0:
                        self.cells[(r, c)].insert(0, str(val))
        except InvalidSudokuError as e:
            messagebox.showerror("Invalid String", str(e))

    def solve_board(self):
        current_grid = []
        for r in range(9):
            row_data = []
            for c in range(9):
                val = self.cells[(r, c)].get()
                row_data.append(int(val) if val else 0)
            current_grid.append(row_data)

        try:
            board_obj = SudokuBoard(current_grid)
            solver = SudokuSolver(board_obj)

            self.config(cursor="watch")
            self.update_idletasks()

            if solver.solve_instant():
                for r in range(9):
                    for c in range(9):
                        if not self.cells[(r, c)].get():
                            self.cells[(r, c)].insert(0, str(board_obj.grid[r][c]))
                            self.cells[(r, c)].config(fg="#27ae60")

                self.config(cursor="")  
                messagebox.showinfo("Success",
                                    "Puzzle Solved!\n\nCheck your terminal/console to see the exact execution time measured by your custom @time_it decorator!")
            else:
                self.config(cursor="")  # Reset mouse back to normal
                messagebox.showerror("Unsolvable", "The algorithm determined this board cannot be solved.")

        except InvalidSudokuError as e:
            self.config(cursor="")  # Reset mouse back to normal
            messagebox.showerror("Invalid Board", str(e))

class PlayGameFrame(tk.Frame):
    def __init__(self, parent, go_back_callback):
        super().__init__(parent, bg="#cd6090")
        self.go_back = go_back_callback
        self.timer_id = None
        self.highlight_color = "#9c9c9c"
        self.start_new_game()

    def start_new_game(self):
        if self.timer_id:
            self.after_cancel(self.timer_id)

        for widget in self.winfo_children():
            widget.destroy()

        self.mistakes = 0
        self.cells = {}
        self.selected_cell = None
        self.final_time_str = "00:00"
        self.tracker_labels = {}

        generator = SudokuGenerator()
        self.puzzle_board, self.solved_board = generator.create_puzzle(difficulty=35)

        self.build_ui()
        self.populate_board()

        self.start_time = time.time()
        self.update_timer()

        self.update_idletasks()
        self.focus_set()

    def update_timer(self):
        elapsed = int(time.time() - self.start_time)
        mins, secs = divmod(elapsed, 60)
        self.final_time_str = f"{mins:02d}:{secs:02d}"

        if hasattr(self, 'time_label') and self.time_label.winfo_exists():
            self.time_label.config(text=f"Time: {self.final_time_str}")
            self.timer_id = self.after(1000, self.update_timer)

    def validate_input(self, P):
        if P == "": return True
        if P.isdigit() and len(P) == 1 and P != '0': return True
        return False

    def build_ui(self):
        top_frame = tk.Frame(self, bg="#cd6090")
        top_frame.pack(fill="x", pady=10, padx=20)

        self.mistakes_label = tk.Label(top_frame, text=f"Mistakes: {self.mistakes}/3", font=("Helvetica", 14),
                                       bg="#cd6090", fg="#ecf0f1")
        self.mistakes_label.pack(side="left")

        self.time_label = tk.Label(top_frame, text="Time: 00:00", font=("Helvetica", 14), bg="#cd6090", fg="#ecf0f1")
        self.time_label.pack(side="right")

        grid_frame = tk.Frame(self, bg="black", bd=2)
        grid_frame.pack(pady=10)

        vcmd = (self.register(self.validate_input), '%P')

        for row in range(9):
            for col in range(9):
                padx = (1, 3) if col % 3 == 2 and col != 8 else (1, 1)
                pady = (1, 3) if row % 3 == 2 and row != 8 else (1, 1)

                cell = tk.Entry(
                    grid_frame, width=2, font=("Helvetica", 24, "bold"), justify="center",
                    bd=0, bg="#ecf0f1", fg="#2c3e50", highlightthickness=0,
                    validate="key", validatecommand=vcmd
                )
                cell.grid(row=row, column=col, padx=padx, pady=pady, ipady=5)
                self.cells[(row, col)] = cell

                cell.bind("<KeyRelease>", lambda event, r=row, c=col: self.check_input(event, r, c))
                cell.bind("<FocusIn>", lambda event, r=row, c=col: self.set_selected(r, c))

        tracker_frame = tk.Frame(self, bg="#cd6090")
        tracker_frame.pack(fill="x", pady=(0, 10))

        tracker_inner = tk.Frame(tracker_frame, bg="#cd6090")
        tracker_inner.pack(anchor="center")

        for i in range(1, 10):
            lbl = tk.Label(tracker_inner, text=str(i), font=("Helvetica", 18, "bold"), bg="#cd6090", fg="black",
                           width=2)
            lbl.pack(side="left", padx=3)
            self.tracker_labels[str(i)] = lbl

        bottom_frame = tk.Frame(self, bg="#cd6090")
        bottom_frame.pack(fill="x", pady=5)

        btn_hint = tk.Button(bottom_frame, text="Hint", bg="#f1c40f", bd=0, highlightthickness=0,
                             highlightbackground="#cd6090", command=self.use_hint)
        btn_hint.pack(side="left", padx=10, expand=True, fill="x")

        btn_erase = tk.Button(bottom_frame, text="Erase", bg="#95a5a6", bd=0, highlightthickness=0,
                              highlightbackground="#cd6090", command=self.erase_cell)
        btn_erase.pack(side="left", padx=10, expand=True, fill="x")

        btn_back = tk.Button(bottom_frame, text="Back to Menu", bg="#e74c3c", bd=0, highlightthickness=0,
                             highlightbackground="#cd6090", command=self.go_back)
        btn_back.pack(side="left", padx=10, expand=True, fill="x")

    def populate_board(self):
        for r in range(9):
            for c in range(9):
                val = self.puzzle_board[r][c]
                if val != 0:
                    self.cells[(r, c)].insert(0, str(val))
                    self.cells[(r, c)].config(state="readonly", readonlybackground="#ecf0f1", fg="#2980b9")
        self.update_number_tracker()

    def update_number_tracker(self):
        if not hasattr(self, 'tracker_labels'): return
        counts = {str(i): 0 for i in range(1, 10)}

        for r in range(9):
            for c in range(9):
                val = self.cells[(r, c)].get()
                if val and val == str(self.solved_board[r][c]):
                    counts[val] += 1

        for num, count in counts.items():
            lbl = self.tracker_labels[num]
            if count >= 9:
                lbl.config(fg="#95a5a6", font=("Helvetica", 18, "overstrike"))
            else:
                lbl.config(fg="black", font=("Helvetica", 18, "bold"))

    def clear_highlights(self):
        for r in range(9):
            for c in range(9):
                widget = self.cells[(r, c)]
                if widget['bg'] == self.highlight_color:
                    widget.config(bg="#ecf0f1")
                if widget['readonlybackground'] == self.highlight_color:
                    widget.config(readonlybackground="#ecf0f1")

    def highlight_numbers(self, target_val):
        self.clear_highlights()
        if not target_val: return
        for r in range(9):
            for c in range(9):
                widget = self.cells[(r, c)]
                if widget.get() == target_val:
                    if widget['state'] == 'readonly':
                        widget.config(readonlybackground=self.highlight_color)
                    else:
                        widget.config(bg=self.highlight_color)

    def set_selected(self, row, col):
        self.selected_cell = (row, col)
        val = self.cells[(row, col)].get()
        self.highlight_numbers(val)

    def erase_cell(self):
        if self.selected_cell:
            r, c = self.selected_cell
            widget = self.cells[(r, c)]
            if widget['state'] != 'readonly':
                widget.delete(0, 'end')
                widget.config(bg="#ecf0f1")
                self.clear_highlights()

    def use_hint(self):
        if self.selected_cell:
            r, c = self.selected_cell
            widget = self.cells[(r, c)]
            if widget['state'] != 'readonly':
                ans = self.solved_board[r][c]
                widget.delete(0, 'end')
                widget.insert(0, str(ans))
                widget.config(fg="#27ae60", state="readonly", readonlybackground="#ecf0f1")
                self.highlight_numbers(str(ans))
                self.update_number_tracker()
                self.check_win()
                return

        empty_cells = [(r, c) for r in range(9) for c in range(9) if
                       self.cells[(r, c)]['state'] != 'readonly' and not self.cells[(r, c)].get()]
        if empty_cells:
            r, c = random.choice(empty_cells)
            ans = self.solved_board[r][c]
            widget = self.cells[(r, c)]
            widget.insert(0, str(ans))
            widget.config(fg="#27ae60", state="readonly", readonlybackground="#ecf0f1")
            self.highlight_numbers(str(ans))
            self.update_number_tracker()
            self.check_win()

    def check_input(self, event, row, col):
        widget = self.cells[(row, col)]
        user_input = widget.get()

        if not user_input:
            widget.config(bg="#ecf0f1")
            self.clear_highlights()
            return

        correct_answer = str(self.solved_board[row][col])

        if user_input == correct_answer:
            widget.config(fg="#27ae60", state="readonly", readonlybackground=self.highlight_color)
            self.highlight_numbers(user_input)
            self.update_number_tracker()
            self.check_win()
        else:
            widget.config(bg="#ffcccc")
            self.clear_highlights()

            self.mistakes += 1
            self.mistakes_label.config(text=f"Mistakes: {self.mistakes}/3")
            if self.mistakes >= 3:
                self.game_over()

    def check_win(self):
        for r in range(9):
            for c in range(9):
                if self.cells[(r, c)].get() != str(self.solved_board[r][c]):
                    return False
        self.game_won()
        return True

    def game_won(self):
        if self.timer_id:
            self.after_cancel(self.timer_id)

        for widget in self.winfo_children():
            widget.destroy()

        tk.Label(self, text="YOU WIN!", font=("Helvetica", 36, "bold"), fg="gold", bg="#cd6090").pack(pady=(80, 10))
        tk.Label(self, text=f"Time: {self.final_time_str} | Mistakes: {self.mistakes}", font=("Helvetica", 18),
                 bg="#cd6090", fg="white").pack(pady=10)
        tk.Label(self, text="Enter your name:", font=("Helvetica", 14), bg="#cd6090", fg="white").pack(pady=10)

        name_entry = tk.Entry(self, font=("Helvetica", 17), justify="center")
        name_entry.pack(pady=10)
        name_entry.focus_set()

        def save_and_exit():
            name = name_entry.get().strip()
            if not name:
                name = "Anonymous"
            self.save_score(name)
            self.go_back()

        btn_frame = tk.Frame(self, bg="#cd6090")
        btn_frame.pack(pady=30)
        tk.Button(btn_frame, text="Save Score", font=("Helvetica", 17), bg="#2ecc71", bd=0, highlightthickness=0,
                  highlightbackground="#cd6090", width=12, command=save_and_exit).pack(side="left", padx=10)
        tk.Button(btn_frame, text="Menu", font=("Helvetica", 17), bg="#e74c3c", bd=0, highlightthickness=0,
                  highlightbackground="#cd6090", width=12, command=self.go_back).pack(side="left", padx=10)

    def save_score(self, name):
        data = []
        if os.path.exists("leaderboard.json"):
            with open("leaderboard.json", "r") as file:
                try:
                    data = json.load(file)
                except json.JSONDecodeError:
                    pass

        data.append({
            "name": name,
            "time": self.final_time_str,
            "mistakes": self.mistakes
        })

        data.sort(key=lambda x: (x.get("time", "99:99"), x.get("mistakes", 3)))

        with open("leaderboard.json", "w") as file:
            json.dump(data, file, indent=4)

    def game_over(self):
        if self.timer_id:
            self.after_cancel(self.timer_id)

        for widget in self.winfo_children():
            widget.destroy()

        tk.Label(self, text="GAME OVER", font=("Helvetica", 36, "bold"), fg="black", bg="#cd6090").pack(pady=(120, 10))
        tk.Label(self, text=f"Final Time: {self.final_time_str}", font=("Helvetica", 18), fg="#ecf0f1",
                 bg="#cd6090").pack(pady=10)

        btn_frame = tk.Frame(self, bg="#cd6090")
        btn_frame.pack(pady=40)
        tk.Button(btn_frame, text="Try Again", font=("Helvetica", 17), bd=0, highlightthickness=0,
                  highlightbackground="#cd6090", width=12, command=self.start_new_game).pack(side="left", padx=15)
        tk.Button(btn_frame, text="Menu", font=("Helvetica", 17), bd=0, highlightthickness=0,
                  highlightbackground="#cd6090", width=12, command=self.go_back).pack(side="left", padx=15)


class SudokuGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Sudoku Master")
        self.root.geometry("450x650")
        self.root.configure(bg="#cd6090")

        self.current_frame = None
        self.build_main_menu()

    def switch_frame(self, new_frame_class):
        if self.current_frame:
            self.current_frame.destroy()

        self.current_frame = new_frame_class(self.root, go_back_callback=self.build_main_menu)
        self.current_frame.pack(expand=True, fill="both")

    def build_main_menu(self):
        if self.current_frame:
            self.current_frame.destroy()

        self.current_frame = tk.Frame(self.root, bg="#cd6090")
        self.current_frame.pack(expand=True, fill="both")

        tk.Label(self.current_frame, text="SUDOKU\nSOLVER & GAME", font=("Helvetica", 30, "bold"), bg="#cd6090",
                 fg="#ecf0f1").pack(pady=(60, 40))

        tk.Button(self.current_frame, text="1. Play Sudoku", font=("Helvetica", 17), width=20, bg="#3498db", bd=0,
                  highlightthickness=0, highlightbackground="#cd6090",
                  command=lambda: self.switch_frame(PlayGameFrame)).pack(pady=10)

        # Link the button to our new class!
        tk.Button(self.current_frame, text="2. Auto-Solve", font=("Helvetica", 17), width=20, bg="#2ecc71", bd=0,
                  highlightthickness=0, highlightbackground="#cd6090",
                  command=lambda: self.switch_frame(SolveCustomFrame)).pack(pady=10)

        tk.Button(self.current_frame, text="3. Leaderboard", font=("Helvetica", 17), width=20, bg="#f1c40f", bd=0,
                  highlightthickness=0, highlightbackground="#cd6090",
                  command=lambda: self.switch_frame(LeaderboardFrame)).pack(pady=10)
        tk.Button(self.current_frame, text="4. Exit", font=("Helvetica", 17), width=20, bg="#e74c3c", bd=0,
                  highlightthickness=0, highlightbackground="#cd6090", command=self.root.quit).pack(pady=10)


def main():
    root = tk.Tk()
    app = SudokuGUI(root)
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\nProgram interrupted by user. Exiting safely.")


if __name__ == "__main__":
    main()