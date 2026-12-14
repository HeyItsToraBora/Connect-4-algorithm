"""
FourSight  |  board.py  -  Connect Four game rules (the "state space" of our search problem)

Lecture 2 terms:
    State            -> the 6x7 board
    Successor func.  -> drop a piece in any column that is not full
    Goal / terminal  -> 4 in a row (win) or a full board (draw)
"""

ROWS = 6
COLS = 7

EMPTY = 0
HUMAN = 1   # MIN player
AI = 2      # MAX player

WINDOW_LENGTH = 4


def create_board():
    """Empty board. Row 0 is the BOTTOM row."""
    return [[EMPTY] * COLS for _ in range(ROWS)]


def copy_board(board):
    return [row[:] for row in board]


def is_valid_location(board, col):
    """A column is playable if its top cell is empty."""
    return board[ROWS - 1][col] == EMPTY


def get_valid_locations(board):
    """All legal moves (the branching factor b is at most 7)."""
    return [c for c in range(COLS) if is_valid_location(board, c)]


def get_next_open_row(board, col):
    for r in range(ROWS):
        if board[r][col] == EMPTY:
            return r
    return None


def drop_piece(board, row, col, piece):
    board[row][col] = piece


def winning_move(board, piece):
    """True if `piece` has 4 in a row anywhere."""
    # horizontal
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c + i] == piece for i in range(4)):
                return True
    # vertical
    for r in range(ROWS - 3):
        for c in range(COLS):
            if all(board[r + i][c] == piece for i in range(4)):
                return True
    # diagonal /
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r + i][c + i] == piece for i in range(4)):
                return True
    # diagonal \
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(board[r - i][c + i] == piece for i in range(4)):
                return True
    return False


def is_terminal_node(board):
    """Game over: someone won or no moves left (draw)."""
    return (winning_move(board, HUMAN)
            or winning_move(board, AI)
            or len(get_valid_locations(board)) == 0)


def print_board(board):
    """Print with row 0 at the bottom, like a real Connect Four board."""
    symbols = {EMPTY: ".", HUMAN: "X", AI: "O"}
    print()
    for r in reversed(range(ROWS)):
        print("| " + " ".join(symbols[board[r][c]] for c in range(COLS)) + " |")
    print("+" + "-" * (COLS * 2 + 1) + "+")
    print("  " + " ".join(str(c + 1) for c in range(COLS)))
    print()
