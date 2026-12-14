"""
FourSight  |  play_console.py  -  Play Connect Four against the AI in the terminal.
Run:  python play_console.py
"""

import random
import time

from board import (create_board, print_board, is_valid_location,
                   get_next_open_row, drop_piece, winning_move,
                   get_valid_locations, HUMAN, AI)
from ai import choose_move


def ask_int(prompt, lo, hi):
    while True:
        try:
            v = int(input(prompt))
            if lo <= v <= hi:
                return v
        except ValueError:
            pass
        print(f"  Please enter a number from {lo} to {hi}.")


def main():
    print("=== FourSight  -  Connect Four: Human (X) vs AI (O) ===")
    print("1) Minimax    2) Alpha-Beta pruning")
    algorithm = "minimax" if ask_int("Choose AI algorithm: ", 1, 2) == 1 else "alphabeta"
    depth = ask_int("Choose difficulty (search depth 1-6): ", 1, 6)

    board = create_board()
    turn = random.choice([HUMAN, AI])
    print("You start!" if turn == HUMAN else "AI starts!")
    print_board(board)

    while True:
        if turn == HUMAN:
            col = ask_int("Your move (column 1-7): ", 1, 7) - 1
            if not is_valid_location(board, col):
                print("  That column is full.")
                continue
            piece = HUMAN
        else:
            t0 = time.perf_counter()
            col, value, stats = choose_move(board, depth, algorithm)
            dt = time.perf_counter() - t0
            print(f"AI ({algorithm}, depth {depth}) plays column {col + 1} | "
                  f"value={value} | nodes={stats.nodes} | time={dt:.3f}s")
            piece = AI

        drop_piece(board, get_next_open_row(board, col), col, piece)
        print_board(board)

        if winning_move(board, piece):
            print("You win!" if piece == HUMAN else "AI wins!")
            break
        if not get_valid_locations(board):
            print("Draw!")
            break
        turn = AI if turn == HUMAN else HUMAN


if __name__ == "__main__":
    main()
