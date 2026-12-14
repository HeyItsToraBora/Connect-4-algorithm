"""
FourSight  |  main.py  -  Connect Four with a graphical interface (Tkinter, built into Python).
Run:  python main.py

Click a column to drop your red piece. The AI (yellow) answers using
Minimax or Alpha-Beta. The side panel shows how many nodes the AI searched.
"""

import time
import tkinter as tk
from tkinter import ttk

from board import (ROWS, COLS, EMPTY, HUMAN, AI, create_board,
                   is_valid_location, get_next_open_row, drop_piece,
                   winning_move, get_valid_locations)
from ai import choose_move

CELL = 80
RADIUS = 32
BOARD_BG = "#1f4fbf"
COLORS = {EMPTY: "#f4f4f4", HUMAN: "#e63946", AI: "#ffd60a"}


class ConnectFourApp:
    def __init__(self, root):
        self.root = root
        root.title("FourSight  -  Connect Four AI (Minimax & Alpha-Beta)")
        root.resizable(False, False)

        # ---------- left: board ----------
        self.canvas = tk.Canvas(root, width=COLS * CELL, height=(ROWS + 1) * CELL,
                                bg="white", highlightthickness=0)
        self.canvas.grid(row=0, column=0, padx=10, pady=10)
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Motion>", self.on_hover)

        # ---------- right: controls ----------
        panel = tk.Frame(root)
        panel.grid(row=0, column=1, sticky="n", padx=10, pady=10)

        tk.Label(panel, text="AI algorithm", font=("Arial", 11, "bold")).pack(anchor="w")
        self.algo = tk.StringVar(value="alphabeta")
        for text, val in [("Minimax", "minimax"), ("Alpha-Beta pruning", "alphabeta")]:
            tk.Radiobutton(panel, text=text, variable=self.algo, value=val).pack(anchor="w")

        tk.Label(panel, text="\nDifficulty (search depth)",
                 font=("Arial", 11, "bold")).pack(anchor="w")
        self.depth = tk.IntVar(value=4)
        ttk.Combobox(panel, textvariable=self.depth, values=[1, 2, 3, 4, 5, 6],
                     width=5, state="readonly").pack(anchor="w")

        tk.Label(panel, text="\nWho starts?", font=("Arial", 11, "bold")).pack(anchor="w")
        self.first = tk.StringVar(value="human")
        tk.Radiobutton(panel, text="Me", variable=self.first, value="human").pack(anchor="w")
        tk.Radiobutton(panel, text="AI", variable=self.first, value="ai").pack(anchor="w")

        tk.Button(panel, text="New game", width=18, command=self.new_game).pack(pady=12)

        self.status = tk.Label(panel, text="", font=("Arial", 12, "bold"), fg="#1f4fbf")
        self.status.pack(anchor="w")

        tk.Label(panel, text="\nLast AI move", font=("Arial", 11, "bold")).pack(anchor="w")
        self.info = tk.Label(panel, text="-", justify="left", font=("Consolas", 10))
        self.info.pack(anchor="w")

        self.new_game()

    # ------------------------------------------------------------------
    def new_game(self):
        self.board = create_board()
        self.game_over = False
        self.info.config(text="-")
        self.draw()
        if self.first.get() == "ai":
            self.status.config(text="AI is thinking...")
            self.root.after(200, self.ai_turn)
        else:
            self.status.config(text="Your turn (red)")

    def draw(self, hover_col=None):
        c = self.canvas
        c.delete("all")
        # hover piece above the board
        if hover_col is not None and not self.game_over:
            x = hover_col * CELL + CELL // 2
            c.create_oval(x - RADIUS, CELL // 2 - RADIUS, x + RADIUS, CELL // 2 + RADIUS,
                          fill=COLORS[HUMAN], outline="")
        c.create_rectangle(0, CELL, COLS * CELL, (ROWS + 1) * CELL, fill=BOARD_BG, outline="")
        for r in range(ROWS):
            for col in range(COLS):
                x = col * CELL + CELL // 2
                y = (ROWS - r) * CELL + CELL // 2      # row 0 is drawn at the bottom
                c.create_oval(x - RADIUS, y - RADIUS, x + RADIUS, y + RADIUS,
                              fill=COLORS[self.board[r][col]], outline="")

    def on_hover(self, event):
        col = event.x // CELL
        if 0 <= col < COLS:
            self.draw(hover_col=col)

    def on_click(self, event):
        if self.game_over or self.status.cget("text").startswith("AI"):
            return
        col = event.x // CELL
        if not (0 <= col < COLS) or not is_valid_location(self.board, col):
            return
        if self.play(col, HUMAN):
            return
        self.status.config(text="AI is thinking...")
        self.root.update()
        self.root.after(50, self.ai_turn)

    def ai_turn(self):
        t0 = time.perf_counter()
        col, value, stats = choose_move(self.board, self.depth.get(), self.algo.get())
        dt = time.perf_counter() - t0
        name = "Minimax" if self.algo.get() == "minimax" else "Alpha-Beta"
        self.info.config(text=(f"Algorithm : {name}\n"
                               f"Depth     : {self.depth.get()}\n"
                               f"Column    : {col + 1}\n"
                               f"Value     : {value}\n"
                               f"Nodes     : {stats.nodes:,}\n"
                               f"Pruned    : {stats.pruned:,} branches\n"
                               f"Time      : {dt:.3f} s"))
        if not self.play(col, AI):
            self.status.config(text="Your turn (red)")

    def play(self, col, piece):
        """Drop a piece. Returns True if the game ended."""
        drop_piece(self.board, get_next_open_row(self.board, col), col, piece)
        self.draw()
        if winning_move(self.board, piece):
            self.game_over = True
            self.status.config(text="You win!" if piece == HUMAN else "AI wins!")
            return True
        if not get_valid_locations(self.board):
            self.game_over = True
            self.status.config(text="Draw!")
            return True
        return False


if __name__ == "__main__":
    root = tk.Tk()
    ConnectFourApp(root)
    root.mainloop()
