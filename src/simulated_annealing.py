"""
simulated_annealing.py — Simulated Annealing for the N-Queens problem.

State  : a complete assignment board[col] = row (one queen per column).
Energy : number of attacking pairs (count_conflicts).
Move   : pick a random column, move its queen to a random different row.

Schedule: geometric cooling  T_k = T0 * alpha^k
          restart when temperature drops below T_min without finding a solution.

Returns
-------
dict with keys:
    'solution'  : list[int] | None
    'solved'    : bool
    'steps'     : int   — total iterations across all restarts
    'restarts'  : int
    'time_s'    : float
"""

import math
import random
import time
from typing import List, Optional, Dict, Any

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from board import count_conflicts


def _random_board(n: int, rng: random.Random) -> List[int]:
    return [rng.randint(0, n - 1) for _ in range(n)]


def _neighbour(board: List[int], rng: random.Random) -> List[int]:
    """Return a new board with one queen moved to a different random row."""
    n = len(board)
    new_board = board[:]
    col = rng.randrange(n)
    current_row = new_board[col]
    # pick a different row
    row = rng.randrange(n - 1)
    if row >= current_row:
        row += 1
    new_board[col] = row
    return new_board


def solve(
    n: int = 8,
    T0: float = 2.0,
    alpha: float = 0.9995,
    T_min: float = 0.01,
    max_restarts: int = 50,
    seed: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Solve N-Queens with Simulated Annealing.

    Parameters
    ----------
    n           : board size
    T0          : initial temperature
    alpha       : cooling rate (geometric)
    T_min       : temperature at which a restart is triggered
    max_restarts: maximum number of restarts
    seed        : random seed

    Returns
    -------
    dict with keys 'solution', 'solved', 'steps', 'restarts', 'time_s'
    """
    rng = random.Random(seed)
    total_steps = 0
    t0 = time.perf_counter()

    for restart in range(max_restarts + 1):
        board = _random_board(n, rng)
        energy = count_conflicts(board)
        T = T0

        while T > T_min:
            total_steps += 1
            if energy == 0:
                elapsed = time.perf_counter() - t0
                return {
                    "solution": board[:],
                    "solved": True,
                    "steps": total_steps,
                    "restarts": restart,
                    "time_s": elapsed,
                }

            candidate = _neighbour(board, rng)
            new_energy = count_conflicts(candidate)
            delta = new_energy - energy

            if delta < 0 or rng.random() < math.exp(-delta / T):
                board = candidate
                energy = new_energy

            T *= alpha

        # Check after cooling
        if energy == 0:
            elapsed = time.perf_counter() - t0
            return {
                "solution": board[:],
                "solved": True,
                "steps": total_steps,
                "restarts": restart,
                "time_s": elapsed,
            }

    elapsed = time.perf_counter() - t0
    return {
        "solution": None,
        "solved": False,
        "steps": total_steps,
        "restarts": max_restarts,
        "time_s": elapsed,
    }
