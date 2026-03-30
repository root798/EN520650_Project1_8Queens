"""tests/test_csp.py — unit tests for src/csp_backtracking.py"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from csp_backtracking import solve
from board import is_valid_solution


class TestCSPSolve:
    def test_returns_dict_keys(self):
        result = solve(8)
        for key in ('solution', 'solved', 'nodes', 'backtracks', 'time_s'):
            assert key in result

    def test_n8_solves(self):
        result = solve(8)
        assert result['solved'] is True
        assert result['solution'] is not None

    def test_n8_solution_valid(self):
        result = solve(8)
        assert is_valid_solution(result['solution'])

    def test_n1_solves(self):
        result = solve(1)
        assert result['solved'] is True
        assert is_valid_solution(result['solution'])

    def test_n4_solves(self):
        result = solve(4)
        assert result['solved'] is True
        assert is_valid_solution(result['solution'])

    def test_n12_solves(self):
        result = solve(12)
        assert result['solved'] is True
        assert is_valid_solution(result['solution'])

    def test_nodes_positive(self):
        result = solve(8)
        assert result['nodes'] > 0

    def test_time_positive(self):
        result = solve(8)
        assert result['time_s'] >= 0.0

    def test_backtracks_nonnegative(self):
        result = solve(8)
        assert result['backtracks'] >= 0

    def test_solution_length(self):
        for n in (4, 6, 8):
            result = solve(n)
            assert len(result['solution']) == n
