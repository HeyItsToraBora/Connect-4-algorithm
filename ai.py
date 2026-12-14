"""
FourSight  |  ai.py  -  The AI player: Minimax and Alpha-Beta pruning (Lecture 4)

The AI is MAX, the human is MIN.
Connect Four is too big to search to the end (about 4.5 trillion positions),
so, as in the lecture, we:
    1. Select a depth-bound  (the difficulty level)
    2. Compute an evaluation function at the cut-off nodes
    3. Propagate values up: max at MAX nodes, min at MIN nodes
"""

import math
import random

from board import (ROWS, COLS, EMPTY, HUMAN, AI, WINDOW_LENGTH,
                   copy_board, get_valid_locations, get_next_open_row,
                   drop_piece, winning_move, is_terminal_node)

WIN_SCORE = 1_000_000


class SearchStats:
    """Counts how many nodes (board states) the search visits."""

    def __init__(self):
        self.nodes = 0
        self.pruned = 0


# ---------------------------------------------------------------------------
# Heuristic evaluation function  (estimates how good a board is for the AI)
# ---------------------------------------------------------------------------
def evaluate_window(window, piece):
    """Score one group of 4 neighbouring cells."""
    opp = HUMAN if piece == AI else AI
    score = 0
    mine = window.count(piece)
    empty = window.count(EMPTY)
    theirs = window.count(opp)

    if mine == 4:
        score += 100
    elif mine == 3 and empty == 1:
        score += 5          # three in a row with an open cell
    elif mine == 2 and empty == 2:
        score += 2          # two in a row with two open cells

    if theirs == 3 and empty == 1:
        score -= 4          # opponent threatens to win -> bad for us
    return score


def score_position(board, piece):
    """Heuristic value h(n) of a non-terminal board from `piece`'s view."""
    score = 0

    # Prefer the centre column: it belongs to the most possible 4-in-a-rows.
    center = [board[r][COLS // 2] for r in range(ROWS)]
    score += center.count(piece) * 3

    # horizontal windows
    for r in range(ROWS):
        for c in range(COLS - 3):
            score += evaluate_window([board[r][c + i] for i in range(4)], piece)
    # vertical windows
    for c in range(COLS):
        for r in range(ROWS - 3):
            score += evaluate_window([board[r + i][c] for i in range(4)], piece)
    # diagonal /
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            score += evaluate_window([board[r + i][c + i] for i in range(4)], piece)
    # diagonal \
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            score += evaluate_window([board[r - i][c + i] for i in range(4)], piece)
    return score


def ordered_moves(board):
    """Try centre columns first. Better ordering means more alpha-beta cut-offs."""
    return sorted(get_valid_locations(board), key=lambda c: abs(c - COLS // 2))


def terminal_value(board, depth):
    """Utility of a finished game. Faster wins score higher (depth is the remaining depth)."""
    if winning_move(board, AI):
        return WIN_SCORE + depth
    if winning_move(board, HUMAN):
        return -WIN_SCORE - depth
    return 0  # draw


# ---------------------------------------------------------------------------
# 1) Plain MINIMAX  (no pruning: explores every node up to the depth-bound)
# ---------------------------------------------------------------------------
def minimax(board, depth, maximizingPlayer, stats):
    stats.nodes += 1
    valid = ordered_moves(board)

    if is_terminal_node(board):
        return None, terminal_value(board, depth)
    if depth == 0:                                  # depth-bound reached
        return None, score_position(board, AI)

    if maximizingPlayer:                            # MAX = AI
        best_value, best_col = -math.inf, valid[0]
        for col in valid:
            child = copy_board(board)
            drop_piece(child, get_next_open_row(child, col), col, AI)
            _, val = minimax(child, depth - 1, False, stats)
            if val > best_value:
                best_value, best_col = val, col
        return best_col, best_value

    else:                                           # MIN = human
        best_value, best_col = math.inf, valid[0]
        for col in valid:
            child = copy_board(board)
            drop_piece(child, get_next_open_row(child, col), col, HUMAN)
            _, val = minimax(child, depth - 1, True, stats)
            if val < best_value:
                best_value, best_col = val, col
        return best_col, best_value


# ---------------------------------------------------------------------------
# 2) MINIMAX with ALPHA-BETA PRUNING
#    alpha = best value MAX can guarantee so far (lower bound)
#    beta  = best value MIN can guarantee so far (upper bound)
#    if beta <= alpha -> the rest of the children can't change the result: prune
# ---------------------------------------------------------------------------
def alphabeta(board, depth, alpha, beta, maximizingPlayer, stats):
    stats.nodes += 1
    valid = ordered_moves(board)

    if is_terminal_node(board):
        return None, terminal_value(board, depth)
    if depth == 0:
        return None, score_position(board, AI)

    if maximizingPlayer:
        best_value, best_col = -math.inf, valid[0]
        for i, col in enumerate(valid):
            child = copy_board(board)
            drop_piece(child, get_next_open_row(child, col), col, AI)
            _, val = alphabeta(child, depth - 1, alpha, beta, False, stats)
            if val > best_value:
                best_value, best_col = val, col
            alpha = max(alpha, best_value)
            if beta <= alpha:                       # beta cut-off
                stats.pruned += len(valid) - i - 1
                break
        return best_col, best_value

    else:
        best_value, best_col = math.inf, valid[0]
        for i, col in enumerate(valid):
            child = copy_board(board)
            drop_piece(child, get_next_open_row(child, col), col, HUMAN)
            _, val = alphabeta(child, depth - 1, alpha, beta, True, stats)
            if val < best_value:
                best_value, best_col = val, col
            beta = min(beta, best_value)
            if beta <= alpha:                       # alpha cut-off
                stats.pruned += len(valid) - i - 1
                break
        return best_col, best_value


# ---------------------------------------------------------------------------
# Single entry point used by the GUI / console / benchmark
# ---------------------------------------------------------------------------
def choose_move(board, depth, algorithm="alphabeta"):
    """Returns (column, value, stats). algorithm: 'minimax' | 'alphabeta' | 'random'."""
    stats = SearchStats()
    if algorithm == "random":
        return random.choice(get_valid_locations(board)), 0, stats
    if algorithm == "minimax":
        col, val = minimax(board, depth, True, stats)
    else:
        col, val = alphabeta(board, depth, -math.inf, math.inf, True, stats)
    return col, val, stats
