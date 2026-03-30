"""
min_conflicts.py — Min-Conflicts local search for the N-Queens problem.

Algorithm
---------
1. Start from a random complete assignment (one queen per column, random rows).
2. Repeat until solved or max_steps reached:
   a. If no conflicts, return the current assignment.
   b. Pick a conflicted column at random.
   c. Move its queen to the row that minimises conflicts (break ties randomly).

Complexity per step: O(N^2) — scanning all rows for all columns.

Returns
-------
dict with keys:
    'solution'  : list[int] | None
    'solved'    : bool
    'steps'     : int  — number of repair steps taken
    'time_s'    : float
"""

import random
import time
from typing import List, Optional, Dict, Any

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from board import count_conflicts_for_queen


def _random_board(n: int, rng: random.Random) -> List[int]:
    return [rng.randint(0, n - 1) for _ in range(n)]


def _conflicted_columns(board: List[int]) -> List[int]:
    """Return list of column indices whose queens have at least one conflict."""
    return [c for c in range(len(board)) if count_conflicts_for_queen(board, c) > 0]


def _min_conflict_row(board: List[int], col: int, rng: random.Random) -> int:
    """
    Return the row for column `col` that results in the fewest conflicts.
    Ties are broken uniformly at random.
    """
    n = len(board)
    original_row = board[col]
    best_conflicts = float("inf")
    best_rows: List[int] = []

    for row in range(n):
        board[col] = row
        c = count_conflicts_for_queen(board, col)
        if c < best_conflicts:
            best_conflicts = c
            best_rows = [row]
        elif c == best_conflicts:
            best_rows.append(row)

    board[col] = original_row  # restore
    return rng.choice(best_rows)


def solve(
    n: int = 8,
    max_steps: int = 1000,
    seed: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Solve N-Queens with Min-Conflicts.

    Parameters
    ----------
    n         : board size
    max_steps : maximum repair iterations before giving up
    seed      : random seed for reproducibility (None = system random)

    Returns
    -------
    dict with keys 'solution', 'solved', 'steps', 'time_s'
    """
    rng = random.Random(seed)
    board = _random_board(n, rng)
    t0 = time.perf_counter()

    for step in range(max_steps):
        conflicted = _conflicted_columns(board)
        if not conflicted:
            elapsed = time.perf_counter() - t0
            return {
                "solution": board[:],
                "solved": True,
                "steps": step,
                "time_s": elapsed,
            }
        col = rng.choice(conflicted)
        board[col] = _min_conflict_row(board, col, rng)

    elapsed = time.perf_counter() - t0
    # Final check in case the last move solved it
    conflicted = _conflicted_columns(board)
    solved = len(conflicted) == 0
    return {
        "solution": board[:] if solved else None,
        "solved": solved,
        "steps": max_steps,
        "time_s": elapsed,
    }
