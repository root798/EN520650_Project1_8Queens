"""
board.py — shared board representation and conflict counting for the 8-Queens problem.

A board is represented as a list of length N where board[col] = row.
This encoding guarantees no two queens share a column.
"""

from typing import List


def make_board(n: int = 8) -> List[int]:
    """Return an empty board (all queens at row 0)."""
    return [0] * n


def count_conflicts(board: List[int]) -> int:
    """
    Count the total number of attacking pairs on the board.

    Two queens attack each other if they share a row or a diagonal.
    Column conflicts are impossible by construction (one queen per column).

    Returns the number of conflicting pairs (not individual queens).
    """
    n = len(board)
    conflicts = 0
    for i in range(n):
        for j in range(i + 1, n):
            if board[i] == board[j]:               # same row
                conflicts += 1
            elif abs(board[i] - board[j]) == abs(i - j):  # same diagonal
                conflicts += 1
    return conflicts


def count_conflicts_for_queen(board: List[int], col: int) -> int:
    """
    Count conflicts that involve the queen in column `col`.

    Useful for local-search moves that only touch one queen.
    """
    n = len(board)
    conflicts = 0
    for j in range(n):
        if j == col:
            continue
        if board[col] == board[j]:
            conflicts += 1
        elif abs(board[col] - board[j]) == abs(col - j):
            conflicts += 1
    return conflicts


def is_valid_solution(board: List[int]) -> bool:
    """Return True iff the board is a complete, conflict-free solution."""
    n = len(board)
    if len(board) != n:
        return False
    if any(r < 0 or r >= n for r in board):
        return False
    return count_conflicts(board) == 0


def board_to_grid(board: List[int]) -> List[List[str]]:
    """
    Convert a board to a 2-D character grid for display.

    Row 0 is the top of the grid; 'Q' marks a queen, '.' marks an empty cell.
    """
    n = len(board)
    grid = [['.' for _ in range(n)] for _ in range(n)]
    for col, row in enumerate(board):
        grid[row][col] = 'Q'
    return grid


def print_board(board: List[int]) -> None:
    """Pretty-print the board to stdout."""
    grid = board_to_grid(board)
    n = len(board)
    print("  " + " ".join(str(c) for c in range(n)))
    for row in range(n):
        print(f"{row} " + " ".join(grid[row]))
    print()
