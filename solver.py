import tkinter as tk
from tkinter import messagebox
from collections import Counter
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORDS_FILE = os.path.join(BASE_DIR, "words.txt")


COLORS = {
    "EMPTY": "#121213",
    "B": "#787c7e",  # Gray
    "Y": "#c9b458",  # Yellow
    "G": "#6aaa64",  # Green
}
NEXT_STATE = {"B": "Y", "Y": "G", "G": "B"}


class WordleBoardSolver:
    def __init__(self, root):
        self.root = root
        self.root.title("Wordle Solver - 6-Row Board")
        self.root.geometry("620x480")
        self.root.configure(bg="#121213")
        self.root.resizable(False, False)

        self.all_words = self.load_words(WORDS_FILE)
        self.grid_letters = [["" for _ in range(5)] for _ in range(6)]
        self.grid_states = [["B" for _ in range(5)] for _ in range(6)]
        self.cursor_row = 0
        self.cursor_col = 0

        self.setup_ui()
        self.update_board_and_filter()

        # Bind physical keyboard typing directly to the window
        self.root.bind("<Key>", self.on_key_press)

    def load_words(self, filepath):
        if not os.path.exists(filepath):
            messagebox.showerror("Missing File", f"Could not find '{filepath}' in the script directory.")
            return []
        with open(filepath, "r", encoding="utf-8") as f:
            words = [line.strip().lower() for line in f if len(line.strip()) == 5 and line.strip().isalpha()]
        return list(dict.fromkeys(words))

    def setup_ui(self):
        main_frame = tk.Frame(self.root, bg="#121213")
        main_frame.pack(fill="both", expand=True, padx=20, pady=15)

        # Left Side: 6x5 Wordle Grid
        left_frame = tk.Frame(main_frame, bg="#121213")
        left_frame.pack(side="left", padx=(0, 20))

        tk.Label(
            left_frame, text="WORDLE BOARD", font=("Helvetica", 15, "bold"),
            bg="#121213", fg="#ffffff"
        ).pack(pady=(0, 5))

        tk.Label(
            left_frame, text="Type letters • Click tile to change color",
            font=("Helvetica", 9), bg="#121213", fg="#a0a0a0"
        ).pack(pady=(0, 10))

        grid_frame = tk.Frame(left_frame, bg="#121213")
        grid_frame.pack()

        self.tiles = []
        for r in range(6):
            row_tiles = []
            for c in range(5):
                btn = tk.Button(
                    grid_frame, text="", font=("Helvetica", 18, "bold"),
                    width=3, height=1, bg=COLORS["EMPTY"], fg="#ffffff",
                    activebackground="#3a3a3c", activeforeground="#ffffff",
                    relief="solid", bd=1, highlightthickness=0, cursor="hand2",
                    command=lambda row=r, col=c: self.on_tile_click(row, col)
                )
                btn.grid(row=r, column=c, padx=3, pady=3)
                row_tiles.append(btn)
            self.tiles.append(row_tiles)

        # Reset Button under board
        tk.Button(
            left_frame, text="Clear Board", font=("Helvetica", 10, "bold"),
            bg="#3a3a3c", fg="#ffffff", width=16, bd=0, pady=7, cursor="hand2",
            command=self.reset_board
        ).pack(pady=(15, 0))

        # Right Side: Live Suggestions
        right_frame = tk.Frame(main_frame, bg="#121213")
        right_frame.pack(side="right", fill="both", expand=True)

        tk.Label(
            right_frame, text="SUGGESTIONS", font=("Helvetica", 15, "bold"),
            bg="#121213", fg="#ffffff"
        ).pack(pady=(0, 5))

        self.status_label = tk.Label(
            right_frame, text="", font=("Helvetica", 10),
            bg="#121213", fg="#6aaa64"
        )
        self.status_label.pack(pady=(0, 10))

        self.rec_listbox = tk.Listbox(
            right_frame, font=("Courier", 13, "bold"), width=18, height=13,
            bg="#1a1a1b", fg="#ffffff", selectbackground="#538d4e",
            bd=0, highlightthickness=1, highlightbackground="#3a3a3c", justify="center"
        )
        self.rec_listbox.pack(fill="both", expand=True)
        self.rec_listbox.bind("<<ListboxSelect>>", self.fill_from_suggestion)

        tk.Label(
            right_frame, text="Click a word above to place\nit into the active row",
            font=("Helvetica", 8), bg="#121213", fg="#a0a0a0"
        ).pack(pady=(8, 0))

    def on_key_press(self, event):
        char = event.char.upper()

        if event.keysym == "BackSpace":
            if self.cursor_col > 0:
                self.cursor_col -= 1
                self.grid_letters[self.cursor_row][self.cursor_col] = ""
                self.grid_states[self.cursor_row][self.cursor_col] = "B"
            elif self.cursor_row > 0 and self.cursor_col == 0:
                # Move back to end of previous row if current row is empty
                self.cursor_row -= 1
                self.cursor_col = 4
                self.grid_letters[self.cursor_row][self.cursor_col] = ""
                self.grid_states[self.cursor_row][self.cursor_col] = "B"
            self.update_board_and_filter()

        elif event.keysym in ("Return", "Down"):
            if self.cursor_row < 5:
                self.cursor_row += 1
                self.cursor_col = 0
                self.update_board_and_filter()

        elif event.keysym == "Up":
            if self.cursor_row > 0:
                self.cursor_row -= 1
                self.cursor_col = 0
                self.update_board_and_filter()

        elif len(char) == 1 and char.isalpha():
            if self.cursor_row < 6 and self.cursor_col < 5:
                self.grid_letters[self.cursor_row][self.cursor_col] = char
                self.cursor_col += 1
                if self.cursor_col == 5 and self.cursor_row < 5:
                    self.cursor_row += 1
                    self.cursor_col = 0
                self.update_board_and_filter()

    def on_tile_click(self, row, col):
        # Set active cursor to clicked row so you can type or fill suggestions there
        self.cursor_row = row
        # Find first empty slot in clicked row, or set to 0
        empty_cols = [c for c in range(5) if self.grid_letters[row][c] == ""]
        self.cursor_col = empty_cols[0] if empty_cols else 0

        # If the tile already has a letter, cycle its color (Gray -> Yellow -> Green)
        if self.grid_letters[row][col] != "":
            current_state = self.grid_states[row][col]
            self.grid_states[row][col] = NEXT_STATE[current_state]

        self.update_board_and_filter()

    def fill_from_suggestion(self, event):
        selection = self.rec_listbox.curselection()
        if not selection:
            return
        word = self.rec_listbox.get(selection[0]).strip().upper()
        if len(word) != 5 or not word.isalpha():
            return

        # Fill into the currently active row
        target_row = self.cursor_row
        for c in range(5):
            self.grid_letters[target_row][c] = word[c]
            self.grid_states[target_row][c] = "B"

        if target_row < 5:
            self.cursor_row = target_row + 1
            self.cursor_col = 0

        self.update_board_and_filter()

    def get_feedback_pattern(self, guess, target):
        pattern = ["B"] * 5
        target_chars = list(target)
        for i in range(5):
            if guess[i] == target[i]:
                pattern[i] = "G"
                target_chars[i] = None
        for i in range(5):
            if pattern[i] == "B" and guess[i] in target_chars:
                pattern[i] = "Y"
                target_chars[target_chars.index(guess[i])] = None
        return "".join(pattern)

    def update_board_and_filter(self):
        # 1. Redraw all 30 tiles
        for r in range(6):
            for c in range(5):
                letter = self.grid_letters[r][c]
                state = self.grid_states[r][c]
                bg_color = COLORS[state] if letter else COLORS["EMPTY"]

                # Highlight the active cursor cell border
                is_cursor = (r == self.cursor_row and c == self.cursor_col)
                border_width = 2 if is_cursor else 1

                self.tiles[r][c].config(
                    text=letter,
                    bg=bg_color,
                    activebackground=bg_color,
                    bd=border_width
                )

        # 2. Filter possible words using every completed 5-letter row
        filtered = list(self.all_words)
        for r in range(6):
            row_word = "".join(self.grid_letters[r]).lower()
            if len(row_word) == 5:
                feedback = "".join(self.grid_states[r])
                filtered = [
                    w for w in filtered
                    if self.get_feedback_pattern(row_word, w) == feedback
                ]

        # 3. Update suggestions list
        count = len(filtered)
        self.status_label.config(text=f"{count} possible words")
        self.rec_listbox.delete(0, tk.END)

        if count == 0:
            self.rec_listbox.insert(tk.END, "No matches!")
            return

        letter_counts = Counter(char for word in filtered for char in set(word))
        ranked = sorted(
            filtered,
            key=lambda w: sum(letter_counts[c] for c in set(w)),
            reverse=True
        )

        for word in ranked[:20]:
            self.rec_listbox.insert(tk.END, word.upper())

    def reset_board(self):
        self.grid_letters = [["" for _ in range(5)] for _ in range(6)]
        self.grid_states = [["B" for _ in range(5)] for _ in range(6)]
        self.cursor_row = 0
        self.cursor_col = 0
        self.update_board_and_filter()


if __name__ == "__main__":
    root = tk.Tk()
    app = WordleBoardSolver(root)
    root.mainloop()
