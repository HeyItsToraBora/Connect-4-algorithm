"""
FourSight  |  benchmark.py  -  Experiment for the report: Minimax vs Alpha-Beta.

1) For the same positions and the same depth, both algorithms must choose the
   SAME best value (alpha-beta never changes the answer, it only skips work).
2) Count the nodes visited and the time taken by each one.
3) Let the AI play 20 games against a random player to show it plays well.

Run:  python benchmark.py
"""

import random
import time

from board import (create_board, get_next_open_row, drop_piece,
                   winning_move, get_valid_locations, HUMAN, AI)
from ai import choose_move


def random_position(n_moves, seed):
    """A reproducible mid-game position made of random legal moves."""
    rng = random.Random(seed)
    while True:
        board = create_board()
        piece = HUMAN
        ok = True
        for _ in range(n_moves):
            col = rng.choice(get_valid_locations(board))
            drop_piece(board, get_next_open_row(board, col), col, piece)
            if winning_move(board, piece):
                ok = False
                break
            piece = AI if piece == HUMAN else HUMAN
        if ok:
            return board
        seed += 1000
        rng = random.Random(seed)


def compare(depths=(1, 2, 3, 4, 5), positions=5):
    print("\n=== Minimax vs Alpha-Beta (average over", positions, "positions) ===\n")
    print(f"{'Depth':>5} | {'Minimax nodes':>13} | {'Alpha-Beta nodes':>16} | "
          f"{'Saved':>6} | {'Minimax time':>12} | {'AB time':>9} | Same value?")
    print("-" * 92)
    rows = []
    for d in depths:
        mm_nodes = ab_nodes = 0
        mm_time = ab_time = 0.0
        same = True
        for p in range(positions):
            board = random_position(7, seed=p)   # 7 moves played (human first) -> AI to move
            t = time.perf_counter()
            _, v1, s1 = choose_move(board, d, "minimax")
            mm_time += time.perf_counter() - t
            t = time.perf_counter()
            _, v2, s2 = choose_move(board, d, "alphabeta")
            ab_time += time.perf_counter() - t
            mm_nodes += s1.nodes
            ab_nodes += s2.nodes
            same &= (v1 == v2)
        saved = 100 * (1 - ab_nodes / mm_nodes)
        rows.append((d, mm_nodes / positions, ab_nodes / positions, saved,
                     mm_time / positions, ab_time / positions, same))
        print(f"{d:>5} | {mm_nodes / positions:>13.0f} | {ab_nodes / positions:>16.0f} | "
              f"{saved:>5.1f}% | {mm_time / positions:>11.3f}s | {ab_time / positions:>8.3f}s | "
              f"{'YES' if same else 'NO'}")
    return rows


def ai_vs_random(games=20, depth=4):
    print(f"\n=== Alpha-Beta AI (depth {depth}) vs Random player, {games} games ===")
    wins = losses = draws = 0
    for g in range(games):
        random.seed(g)
        board = create_board()
        turn = AI if g % 2 == 0 else HUMAN     # alternate who starts
        while True:
            if turn == AI:
                col, _, _ = choose_move(board, depth, "alphabeta")
            else:
                col = random.choice(get_valid_locations(board))
            drop_piece(board, get_next_open_row(board, col), col, turn)
            if winning_move(board, turn):
                if turn == AI:
                    wins += 1
                else:
                    losses += 1
                break
            if not get_valid_locations(board):
                draws += 1
                break
            turn = HUMAN if turn == AI else AI
    print(f"AI wins: {wins}   Random wins: {losses}   Draws: {draws}\n")


if __name__ == "__main__":
    compare()
    ai_vs_random()
