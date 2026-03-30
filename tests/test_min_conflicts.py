"""tests/test_min_conflicts.py — unit tests for src/min_conflicts.py"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from min_conflicts import solve
from board import is_valid_solution


class TestMinConflictsSolve:
    def test_returns_dict_keys(self):
        result = solve(8, seed=0)
        for key in ('solution', 'solved', 'steps', 'time_s'):
            assert key in result

    def test_n8_solves(self):
        # Run several seeds; min-conflicts is probabilistic
        found = any(solve(8, seed=s)['solved'] for s in range(10))
        assert found

    def test_solution_valid_when_solved(self):
        for seed in range(10):
            result = solve(8, seed=seed)
            if result['solved']:
                assert is_valid_solution(result['solution'])
                break

    def test_n1_solves(self):
        result = solve(1, seed=0)
        assert result['solved'] is True
        assert is_valid_solution(result['solution'])

    def test_n4_solves(self):
        found = any(solve(4, seed=s)['solved'] for s in range(20))
        assert found

    def test_steps_nonnegative(self):
        result = solve(8, seed=0)
        assert result['steps'] >= 0

    def test_max_steps_respected(self):
        result = solve(8, max_steps=5, seed=42)
        assert result['steps'] <= 5

    def test_time_positive(self):
        result = solve(8, seed=0)
        assert result['time_s'] >= 0.0

    def test_reproducible_with_seed(self):
        r1 = solve(8, seed=7)
        r2 = solve(8, seed=7)
        assert r1['solved'] == r2['solved']
        assert r1['steps'] == r2['steps']

    def test_solution_is_none_when_not_solved(self):
        # Force failure with max_steps=0
        result = solve(8, max_steps=0, seed=0)
        # With 0 steps: either solved on init (unlikely) or solution is None
        if not result['solved']:
            assert result['solution'] is None
