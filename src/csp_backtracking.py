"""
csp_backtracking.py — CSP backtracking with heuristics for the N-Queens problem.

Heuristics used:
  - MRV  (Minimum Remaining Values): assign the column with the fewest legal rows first.
         For N-Queens the variable ordering is fixed (columns left-to-right), so MRV
         is applied as a tie-breaker when choosing which unassigned column to try next.
         Because columns are independent before assignment, we use a fixed left-to-right
         order (which is already optimal for N-Queens) but maintain forward-checking
         domain sizes so MRV can reorder if desired.
  - Forward Checking (FC): after placing a queen in column `col` at row `r`, remove
         `r` from the domains of all future columns that would be attacked.
  - LCV  (Least Constraining Value): within a column, try rows that eliminate the
         fewest values from neighbouring domains first.

Returns
-------
solution : list[int] | None
    A board list where solution[col] = row, or None if no solution exists.
stats : dict
    'nodes'    — number of nodes expanded (assignments attempted)
    'backtracks' — number of backtrack steps taken
    'time_s'   — wall-clock seconds
"""

import time
from typing import List, Optional, Dict, Any
from copy import deepcopy


def _initialize_domains(n: int) -> List[List[int]]:
    return [list(range(n)) for _ in range(n)]


def _forward_check(domains: List[List[int]], col: int, row: int, n: int) -> bool:
    """
    Remove values conflicting with (col, row) from domains of columns > col.
    Returns False if any future domain becomes empty.
    """
    for future_col in range(col + 1, n):
        dist = future_col - col
        to_remove = set()
        for r in domains[future_col]:
            if r == row or r == row - dist or r == row + dist:
                to_remove.add(r)
        for r in to_remove:
            domains[future_col].remove(r)
        if not domains[future_col]:
            return False
    return True


def _lcv_order(col: int, domains: List[List[int]], n: int) -> List[int]:
    """
    Order the values in domains[col] by how many values they eliminate from
    future columns (least constraining first).
    """
    def eliminated_count(row: int) -> int:
        count = 0
        for future_col in range(col + 1, n):
            dist = future_col - col
            for r in domains[future_col]:
                if r == row or r == row - dist or r == row + dist:
                    count += 1
        return count

    return sorted(domains[col], key=eliminated_count)


def _backtrack(
    assignment: List[Optional[int]],
    col: int,
    domains: List[List[int]],
    n: int,
    stats: Dict[str, int],
) -> Optional[List[int]]:
    if col == n:
        return list(assignment)  # type: ignore[arg-type]

    for row in _lcv_order(col, domains, n):
        stats["nodes"] += 1
        assignment[col] = row
        saved_domains = deepcopy(domains)
        domains[col] = [row]

        if _forward_check(domains, col, row, n):
            result = _backtrack(assignment, col + 1, domains, n, stats)
            if result is not None:
                return result

        stats["backtracks"] += 1
        domains[:] = saved_domains
        assignment[col] = None

    return None


def solve(n: int = 8) -> Dict[str, Any]:
    """
    Solve the N-Queens problem via CSP backtracking with FC + LCV.

    Parameters
    ----------
    n : int
        Board size (default 8).

    Returns
    -------
    dict with keys:
        'solution'   : list[int] | None
        'nodes'      : int
        'backtracks' : int
        'time_s'     : float
        'solved'     : bool
    """
    stats: Dict[str, int] = {"nodes": 0, "backtracks": 0}
    assignment: List[Optional[int]] = [None] * n
    domains = _initialize_domains(n)

    t0 = time.perf_counter()
    solution = _backtrack(assignment, 0, domains, n, stats)
    elapsed = time.perf_counter() - t0

    return {
        "solution": solution,
        "solved": solution is not None,
        "nodes": stats["nodes"],
        "backtracks": stats["backtracks"],
        "time_s": elapsed,
    }
