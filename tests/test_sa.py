"""tests/test_sa.py — unit tests for src/simulated_annealing.py"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from simulated_annealing import solve
from board import is_valid_solution


class TestSASolve:
    def test_returns_dict_keys(self):
        result = solve(8, seed=0)
        for key in ('solution', 'solved', 'steps', 'restarts', 'time_s'):
            assert key in result

    def test_n8_solves(self):
        # SA is stochastic; check across a few seeds
        found = any(solve(8, seed=s)['solved'] for s in range(5))
        assert found

    def test_solution_valid_when_solved(self):
        for seed in range(10):
            result = solve(8, seed=seed)
            if result['solved']:
                assert is_valid_solution(result['solution'])
                return
        pytest.skip("No solution found in 10 seeds (unexpected)")

    def test_n1_solves(self):
        result = solve(1, seed=0)
        assert result['solved'] is True
        assert is_valid_solution(result['solution'])

    def test_n4_solves(self):
        found = any(solve(4, seed=s)['solved'] for s in range(5))
        assert found

    def test_steps_positive(self):
        result = solve(8, seed=0)
        assert result['steps'] > 0

    def test_restarts_nonnegative(self):
        result = solve(8, seed=0)
        assert result['restarts'] >= 0

    def test_time_positive(self):
        result = solve(8, seed=0)
        assert result['time_s'] >= 0.0

    def test_reproducible_with_seed(self):
        r1 = solve(8, seed=3)
        r2 = solve(8, seed=3)
        assert r1['solved'] == r2['solved']
        assert r1['steps'] == r2['steps']

    def test_solution_none_when_not_solved(self):
        # Force failure: 0 restarts, very high T_min so cooling ends immediately
        result = solve(8, max_restarts=0, T_min=999.0, seed=0)
        if not result['solved']:
            assert result['solution'] is None
