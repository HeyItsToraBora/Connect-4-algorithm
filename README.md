# FourSight: a Connect Four AI built with Minimax & Alpha-Beta Pruning

> *An AI that "sees" several moves ahead before it plays.*

**Course:** Artificial Intelligence / Intelligent Systems, final project
**Project brief:** applying an AI algorithm (search techniques, Minimax, Alpha-Beta or the Nim game) to a game
**Our choice:** the game **Connect Four**, played with **Minimax** and **Minimax + Alpha-Beta pruning**

![FourSight screenshot](screenshot.png)

---

## Table of contents
1. [Project overview](#1-project-overview)
2. [Quick start](#2-quick-start)
3. [Repository structure](#3-repository-structure)
4. [The game: Connect Four](#4-the-game-connect-four)
5. [Connect Four as a search problem](#5-connect-four-as-a-search-problem)
6. [Why we need a depth-bound and an evaluation function](#6-why-we-need-a-depth-bound-and-an-evaluation-function)
7. [The heuristic evaluation function](#7-the-heuristic-evaluation-function)
8. [Algorithm 1: Minimax](#8-algorithm-1-minimax)
9. [Algorithm 2: Alpha-Beta pruning](#9-algorithm-2-alpha-beta-pruning)
10. [File-by-file code walkthrough](#10-file-by-file-code-walkthrough)
11. [How to use the program](#11-how-to-use-the-program)
12. [Experiment & results](#12-experiment--results)
13. [Mapping to the course lectures](#13-mapping-to-the-course-lectures)
14. [Limitations & future work](#14-limitations--future-work)
15. [References](#15-references)

---

## 1. Project overview

FourSight lets a human play **Connect Four** against a computer opponent. The computer picks its moves with one of two adversarial search algorithms from Lecture 4 (Game Playing):

| Algorithm | Idea |
|---|---|
| **Minimax** | Explore every possible sequence of moves up to a fixed depth. Assume the opponent always plays its best reply, then pick the move with the best guaranteed outcome. |
| **Alpha-Beta pruning** | Gives exactly the same answer as Minimax, but skips ("prunes") branches that cannot change the decision, which makes it much faster. |

The project has:
* a **graphical game** (Tkinter), where you choose the algorithm, the difficulty and who moves first, and see live search statistics;
* a **terminal version** of the same game;
* a **benchmark script** that measures how many nodes each algorithm explores and how long it takes;
* this documentation.

Everything uses **only the Python standard library**, so there is nothing to install.

---

## 2. Quick start

**Requirements:** Python 3.8 or newer. On Windows and macOS, Tkinter is included with the official Python installer. On Linux, run `sudo apt install python3-tk` if it is missing.

```bash
cd "IS final"

python main.py            # graphical game (recommended)
python play_console.py    # play in the terminal
python benchmark.py       # run the Minimax vs Alpha-Beta experiment
```

---

## 3. Repository structure

```
IS final/
├── main.py            # Graphical interface (Tkinter): the main way to play
├── play_console.py    # Text-based version of the game for the terminal
├── board.py           # Game rules: board, legal moves, dropping pieces, win detection
├── ai.py              # The AI: evaluation function, Minimax, Alpha-Beta, choose_move()
├── benchmark.py       # Experiment comparing Minimax and Alpha-Beta (nodes, time, correctness)
├── screenshot.png     # Screenshot of the GUI used in this README
├── .gitignore         # Keeps __pycache__ and virtual environments out of git
└── README.md          # This file
```

How the files depend on each other:

```
main.py ─────────┐
play_console.py ─┼──► ai.py ──► board.py
benchmark.py ────┘      ▲
        └───────────────┴──────► board.py
```

`board.py` knows nothing about AI. `ai.py` knows nothing about screens. The three front-end scripts only call `choose_move()` and the board functions. Because of this separation, either part can be changed without touching the other.

---

## 4. The game: Connect Four

* The board is **6 rows × 7 columns** and stands upright.
* Players take turns dropping a piece into a column. The piece falls to the **lowest empty cell** of that column.
* The first player to make **4 in a row** (horizontally, vertically or diagonally) wins.
* If all 42 cells are filled and nobody has won, the game is a **draw**.
* In FourSight the human plays **red** (`X` in the terminal) and the AI plays **yellow** (`O`).

**Game type (Lecture 4 classification)**

| Property | Connect Four |
|---|---|
| Deterministic or stochastic? | **Deterministic** (no dice, no randomness) |
| Number of players | **2** |
| Zero-sum? | **Yes**: one player's win is the other's loss |
| Perfect information? | **Yes**: both players see the whole board |

Deterministic, two-player, zero-sum, perfect-information games are exactly the games that Minimax is designed for.

---

## 5. Connect Four as a search problem

Using the definition from Lecture 2 (a search problem has a state space, a successor function, a start state and a goal test):

| Search-problem component | In FourSight | Code |
|---|---|---|
| **State** | A 6×7 grid of `EMPTY / HUMAN / AI` | `create_board()` |
| **Successor function (actions)** | Drop the current player's piece in any column that is not full | `get_valid_locations()`, `drop_piece()` |
| **Branching factor b** | At most **7** | `COLS = 7` |
| **Start state** | Empty board | `create_board()` |
| **Terminal test** | Someone has 4 in a row, or the board is full | `is_terminal_node()` |
| **Utility (terminal states)** | AI wins: +1,000,000; human wins: −1,000,000; draw: 0 | `terminal_value()` |

The **game tree** has the current board as its root. Each child is the board after one possible move, and the levels alternate between **MAX** (the AI's turn) and **MIN** (the human's turn).

---

## 6. Why we need a depth-bound and an evaluation function

Connect Four has about **4.5 × 10¹²** reachable positions, and a game can last 42 moves. Searching the whole tree on every move is impossible in practice.

We therefore follow the method from Lecture 4:

1. **Select a depth-bound *d*.** The AI only looks *d* moves ahead. This is the **difficulty** setting (1 to 6).
2. **Compute an evaluation function** at the nodes where the search stops (the "cut-off" nodes). It estimates how good the board is for the AI.
3. **Propagate the values** back to the root: take the **max** at MAX nodes and the **min** at MIN nodes.

A larger *d* makes the AI stronger but slower.

---

## 7. The heuristic evaluation function

`score_position(board, AI)` in `ai.py` is the heuristic h(n) from Lecture 3. It estimates how promising a board that is not yet finished looks for the AI.

The function examines every **window** of 4 consecutive cells (horizontal, vertical and both diagonals), 69 windows in total, and scores each one with `evaluate_window()`:

| Contents of the 4-cell window | Score | Reason |
|---|---|---|
| 4 AI pieces | **+100** | Connected four |
| 3 AI pieces + 1 empty | **+5** | One move from winning |
| 2 AI pieces + 2 empty | **+2** | Building a threat |
| 3 human pieces + 1 empty | **−4** | Opponent threatens to win, so this must be blocked |

It also adds **+3 for every AI piece in the centre column**. The centre column takes part in the largest number of possible 4-in-a-rows, so controlling it is a well-known strategy.

**Terminal boards** are not estimated. They get their exact utility from `terminal_value()`. The remaining depth is added to a win and subtracted from a loss, so the AI **prefers faster wins and slower losses**.

---

## 8. Algorithm 1: Minimax

**Idea.** The AI (MAX) assumes the human (MIN) always plays the move that is worst for the AI. It chooses the move whose *worst-case* outcome is best.

**Pseudocode** (what `minimax()` in `ai.py` does):

```
minimax(board, depth, maximizingPlayer):
    if board is terminal:  return exact utility
    if depth == 0:         return evaluation function
    if maximizingPlayer:                 # AI's turn
        value = -∞
        for each legal column:
            value = max(value, minimax(child, depth-1, False))
        return value
    else:                                # human's turn
        value = +∞
        for each legal column:
            value = min(value, minimax(child, depth-1, True))
        return value
```

The function returns both the **value** and the **column** that achieves it, so the root call tells the AI which move to play.

**Properties (Lecture 4)**
* Complete: yes, if the tree is finite.
* Optimal: yes, against an optimal opponent, *within the depth-bound*.
* Time complexity: **O(b^d)**. Depth 5 means up to 7⁵ = 16,807 leaf positions.
* Space complexity: **O(b·d)**, because the search is depth-first.

---

## 9. Algorithm 2: Alpha-Beta pruning

Minimax wastes time on branches that cannot change the final decision. Alpha-Beta keeps two bounds as it searches:

* **α (alpha)** is the best value that **MAX** can already guarantee on the current path. It is a lower bound and **never decreases**.
* **β (beta)** is the best value that **MIN** can already guarantee on the current path. It is an upper bound and **never increases**.

When **β ≤ α**, the current node's remaining children cannot affect the result, because the other player would never allow this line. They are **pruned**.

```python
# MAX node
alpha = max(alpha, best_value)
if beta <= alpha:      # beta cut-off
    break
# MIN node
beta = min(beta, best_value)
if beta <= alpha:      # alpha cut-off
    break
```

The structure is the same as the course's `AlphaBeta.ipynb` lab: a `maximizingPlayer` flag, α starting at −∞ and β at +∞, and `if beta <= alpha: break`.

**Move ordering.** Pruning works best when good moves are tried first. `ordered_moves()` tries the columns from the centre outwards (3, 2, 4, 1, 5, 0, 6), because central moves are usually stronger. This produces many more cut-offs.

**Properties**
* Returns **exactly the same value as Minimax**, and our benchmark checks this.
* Best-case time is **O(b^(d/2))**, so in the same time it can search about twice as deep as Minimax.

---

## 10. File-by-file code walkthrough

### `board.py`: game rules
| Name | Purpose |
|---|---|
| `ROWS, COLS` | Board size (6 × 7) |
| `EMPTY, HUMAN, AI` | Cell values 0, 1, 2. HUMAN is MIN and AI is MAX |
| `create_board()` | Returns an empty 6×7 list of lists. **Row 0 is the bottom row** |
| `copy_board(board)` | Copies the board so the search can try moves without changing the real game |
| `is_valid_location(board, col)` | True if the column's top cell is empty |
| `get_valid_locations(board)` | List of all playable columns (the legal moves) |
| `get_next_open_row(board, col)` | The row where a piece dropped in `col` would land |
| `drop_piece(board, row, col, piece)` | Places the piece |
| `winning_move(board, piece)` | Checks all horizontal, vertical and diagonal lines for 4 in a row |
| `is_terminal_node(board)` | True if someone won or the board is full |
| `print_board(board)` | Prints the board in the terminal |

### `ai.py`: the AI
| Name | Purpose |
|---|---|
| `SearchStats` | Counts `nodes` visited and `pruned` branches for one search |
| `evaluate_window(window, piece)` | Scores one 4-cell window (table in section 7) |
| `score_position(board, piece)` | Heuristic evaluation of the whole board |
| `ordered_moves(board)` | Legal columns sorted from the centre outwards |
| `terminal_value(board, depth)` | Exact utility of a finished game |
| `minimax(board, depth, maximizingPlayer, stats)` | Plain Minimax. Returns `(column, value)` |
| `alphabeta(board, depth, alpha, beta, maximizingPlayer, stats)` | Minimax with Alpha-Beta pruning. Returns `(column, value)` |
| `choose_move(board, depth, algorithm)` | Single entry point. `algorithm` is `"minimax"`, `"alphabeta"` or `"random"`. Returns `(column, value, stats)` |

### `main.py`: graphical interface
* `ConnectFourApp` builds the window: a canvas for the board and a side panel with the controls.
* `new_game()` resets the board. If "AI" was chosen to start, it schedules the AI's first move.
* `draw()` repaints the board. Row 0 is drawn at the bottom, and a "ghost" piece follows the mouse.
* `on_click()` handles a human move, then triggers `ai_turn()`.
* `ai_turn()` calls `choose_move()`, times it, and shows the algorithm, depth, column, value, nodes, pruned branches and time.
* `play()` drops a piece and checks for a win or draw.

### `play_console.py`: terminal version
Asks for the algorithm and depth, randomly chooses who starts, then alternates turns. You type a column from 1 to 7. After each AI move it prints the column, value, nodes searched and time.

### `benchmark.py`: experiment
* `random_position(n_moves, seed)` creates a reproducible mid-game board (7 random moves, no winner yet, AI to move).
* `compare()` runs **both algorithms on the same 5 positions** for depths 1 to 5. It records average nodes and time and checks that both returned the **same value**.
* `ai_vs_random()` plays 20 games of the Alpha-Beta AI (depth 4) against a random player, alternating who starts.

---

## 11. How to use the program

### Graphical version (`python main.py`)
1. Choose the **AI algorithm**: Minimax or Alpha-Beta pruning.
2. Choose the **difficulty** (search depth 1–6). Depth 4 is a good default. Depth 6 with plain Minimax can take several seconds per move.
3. Choose **who starts** and click **New game**.
4. Click any column to drop your red piece. The AI answers immediately.
5. The **Last AI move** panel shows what the AI did:

| Field | Meaning |
|---|---|
| Algorithm / Depth | Settings used for this move |
| Column | The column the AI played (1–7) |
| Value | The Minimax value of that move. Positive is good for the AI, around ±1,000,000 means a forced win or loss was found |
| Nodes | Number of board states the search examined |
| Pruned | Number of branches Alpha-Beta skipped (always 0 for Minimax) |
| Time | Thinking time in seconds |

**Demo tip:** play the same position at depth 5 with Minimax, then with Alpha-Beta. The move is the same, but the node count is much lower with Alpha-Beta.

### Terminal version (`python play_console.py`)
Follow the prompts and enter column numbers 1–7.

---

## 12. Experiment & results

`python benchmark.py`: averages over 5 identical mid-game positions.

| Depth | Minimax nodes | Alpha-Beta nodes | Nodes saved | Minimax time | Alpha-Beta time | Same value? |
|---|---|---|---|---|---|---|
| 1 | 8 | 8 | 0.0% | 0.000 s | 0.000 s | YES |
| 2 | 57 | 30 | 47.4% | 0.004 s | 0.002 s | YES |
| 3 | 392 | 119 | 69.6% | 0.020 s | 0.006 s | YES |
| 4 | 2,725 | 460 | 83.1% | 0.130 s | 0.020 s | YES |
| 5 | 18,631 | 1,376 | **92.6%** | 0.894 s | 0.060 s | YES |

**Alpha-Beta AI (depth 4) vs a random player, 20 games: 20 wins, 0 losses, 0 draws.**

**Analysis**
* Minimax nodes grow by about **×7 per level**, which matches b = 7 and O(b^d).
* Alpha-Beta nodes grow by only about **×3 per level**, much closer to the best case O(b^(d/2)).
* At depth 5, Alpha-Beta examines **13.5× fewer nodes** and is about **15× faster**.
* Both algorithms returned the **same value in every test**, which confirms that pruning does not change the decision.
* At depth 1 there is nothing to prune, because there is only one level.
* Times depend on the computer. Node counts are deterministic and identical on any machine.

---

## 13. Mapping to the course lectures

| Lecture / Lab | Topic | Where it appears in FourSight |
|---|---|---|
| Lecture 1 | Rational agents: maximise expected utility | The AI always picks the move with the highest Minimax value |
| Lecture 2 | Search problems, state space, DFS, complexity (b, m) | Section 5. Minimax and Alpha-Beta explore the tree depth-first. O(b^d) analysis |
| Lecture 3 | Informed search, heuristic function h(n) | `score_position()`: a heuristic for boards that are not finished |
| Lecture 4 | Game playing, Minimax, depth-bound, evaluation, Alpha-Beta | `minimax()`, `alphabeta()`, the difficulty depth, the benchmark |
| Lab: BFS / DFS notebooks | Stack-based depth-first exploration | The recursion in Minimax is a DFS over the game tree |
| Lab: AlphaBeta notebook | `minimax(depth, nodeIndex, maximizingPlayer, alpha, beta)` | Same structure and cut-off rule in `alphabeta()` |
| Lecture 7 | Genetic algorithms | Proposed future work: evolve the evaluation weights (section 14) |

---

## 14. Limitations & future work

* **Horizon effect:** the AI cannot see threats beyond its depth-bound.
* **Hand-tuned weights:** the scores +100/+5/+2/−4/+3 were chosen by hand.

Possible improvements:
1. **Iterative deepening:** search depth 1, 2, 3 … until a time limit runs out.
2. **Transposition table:** cache positions that were already evaluated, since the same board can be reached by different move orders.
3. **Genetic Algorithm (Lecture 7):** evolve the evaluation weights by letting AIs play each other, using win rate as fitness.
4. **Expectimax:** model an imperfect human opponent instead of assuming perfect play.

---

## 15. References
* S. Russell & P. Norvig, *Artificial Intelligence: A Modern Approach*, 3rd ed.: Chapter 5, Adversarial Search.
* Course lectures 1–7 and lab notebooks (BFS, DFS, Uniform Cost & Greedy, Alpha-Beta).
* L. V. Allis, *A Knowledge-based Approach of Connect-Four*, 1988: Connect Four is a first-player win with perfect play.
