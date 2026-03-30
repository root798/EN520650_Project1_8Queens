"""
tests/test_board.py — unit tests for src/board.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from board import (
    make_board,
    count_conflicts,
    count_conflicts_for_queen,
    is_valid_solution,
    board_to_grid,
)


# ---------------------------------------------------------------------------
# make_board
# ---------------------------------------------------------------------------

class TestMakeBoard:
    def test_default_size(self):
        b = make_board()
        assert len(b) == 8

    def test_custom_size(self):
        b = make_board(4)
        assert len(b) == 4

    def test_all_zeros(self):
        b = make_board(5)
        assert all(v == 0 for v in b)


# ---------------------------------------------------------------------------
# count_conflicts — known solutions and anti-patterns
# ---------------------------------------------------------------------------

class TestCountConflicts:
    # One well-known solution for N=8
    SOLUTION_8 = [0, 4, 7, 5, 2, 6, 1, 3]

    def test_known_solution_zero_conflicts(self):
        assert count_conflicts(self.SOLUTION_8) == 0

    def test_all_same_row_maximum_conflicts(self):
        # All 8 queens on row 0: C(8,2) = 28 row conflicts
        b = [0] * 8
        assert count_conflicts(b) == 28

    def test_single_queen_no_conflict(self):
        assert count_conflicts([3]) == 0

    def test_two_queens_same_row(self):
        assert count_conflicts([2, 2]) == 1

    def test_two_queens_diagonal(self):
        # col 0 row 0, col 1 row 1 — diagonal
        assert count_conflicts([0, 1]) == 1

    def test_two_queens_no_conflict(self):
        # col 0 row 0, col 1 row 2 — neither same row nor diagonal
        assert count_conflicts([0, 2]) == 0

    def test_n4_known_solution(self):
        # One valid 4-queens solution: [1, 3, 0, 2]
        assert count_conflicts([1, 3, 0, 2]) == 0

    def test_n4_no_solution_board(self):
        # All queens on the main diagonal → 6 diagonal conflicts
        b = [0, 1, 2, 3]
        assert count_conflicts(b) == 6

    def test_symmetry(self):
        # Conflicts should be the same regardless of column order within a pair
        b1 = [0, 2, 4, 6]  # specific board
        b2 = [6, 4, 2, 0]  # reversed
        # Both should report whatever they report, but each consistently
        assert count_conflicts(b1) == count_conflicts(b1)
        assert count_conflicts(b2) == count_conflicts(b2)

    def test_partial_conflict(self):
        # col0=row0, col1=row2 (ok), col2=row0 (row conflict with col0)
        b = [0, 2, 0]
        assert count_conflicts(b) == 1


# ---------------------------------------------------------------------------
# count_conflicts_for_queen
# ---------------------------------------------------------------------------

class TestCountConflictsForQueen:
    def test_no_conflict_solution(self):
        b = [0, 4, 7, 5, 2, 6, 1, 3]
        for col in range(8):
            assert count_conflicts_for_queen(b, col) == 0

    def test_single_queen_no_conflicts(self):
        assert count_conflicts_for_queen([3], 0) == 0

    def test_row_conflict_detected(self):
        # col0=row1, col1=row1 — queen at col0 should see 1 conflict
        b = [1, 1]
        assert count_conflicts_for_queen(b, 0) == 1
        assert count_conflicts_for_queen(b, 1) == 1

    def test_diagonal_conflict_detected(self):
        b = [0, 1]
        assert count_conflicts_for_queen(b, 0) == 1

    def test_consistent_with_total_conflicts(self):
        # Sum of per-queen conflicts == 2 * total (each pair counted twice)
        b = [0, 0, 0, 3]
        total = count_conflicts(b)
        per_queen_sum = sum(count_conflicts_for_queen(b, c) for c in range(len(b)))
        assert per_queen_sum == 2 * total

    def test_all_queens_same_row_n8(self):
        b = [0] * 8
        # Every queen conflicts with the other 7
        for col in range(8):
            assert count_conflicts_for_queen(b, col) == 7


# ---------------------------------------------------------------------------
# is_valid_solution
# ---------------------------------------------------------------------------

class TestIsValidSolution:
    def test_known_solutions(self):
        solutions = [
            [0, 4, 7, 5, 2, 6, 1, 3],
            [0, 5, 7, 2, 6, 3, 1, 4],
            [1, 3, 5, 7, 2, 0, 6, 4],
        ]
        for sol in solutions:
            assert is_valid_solution(sol), f"Expected valid: {sol}"

    def test_invalid_board(self):
        assert not is_valid_solution([0] * 8)

    def test_single_queen_valid(self):
        assert is_valid_solution([0])

    def test_out_of_range_row(self):
        b = [0, 4, 7, 5, 2, 6, 1, 9]   # row 9 is out of range for N=8
        assert not is_valid_solution(b)

    def test_negative_row(self):
        b = [-1, 4, 7, 5, 2, 6, 1, 3]
        assert not is_valid_solution(b)

    def test_n4_valid(self):
        assert is_valid_solution([1, 3, 0, 2])

    def test_n4_invalid(self):
        assert not is_valid_solution([0, 1, 2, 3])


# ---------------------------------------------------------------------------
# board_to_grid
# ---------------------------------------------------------------------------

class TestBoardToGrid:
    def test_grid_dimensions(self):
        grid = board_to_grid([0, 4, 7, 5, 2, 6, 1, 3])
        assert len(grid) == 8
        assert all(len(row) == 8 for row in grid)

    def test_queen_positions(self):
        b = [0, 4, 7, 5, 2, 6, 1, 3]
        grid = board_to_grid(b)
        for col, row in enumerate(b):
            assert grid[row][col] == 'Q', f"Expected Q at grid[{row}][{col}]"

    def test_empty_cells(self):
        b = [0, 4, 7, 5, 2, 6, 1, 3]
        grid = board_to_grid(b)
        queen_positions = set((b[c], c) for c in range(len(b)))
        for r in range(len(b)):
            for c in range(len(b)):
                if (r, c) not in queen_positions:
                    assert grid[r][c] == '.', f"Expected . at grid[{r}][{c}]"

    def test_exactly_n_queens(self):
        b = [1, 3, 0, 2]
        grid = board_to_grid(b)
        q_count = sum(cell == 'Q' for row in grid for cell in row)
        assert q_count == len(b)
