"""tests/test_ga.py — unit tests for src/genetic_algorithm.py"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from genetic_algorithm import solve
from board import is_valid_solution


class TestGASolve:
    def test_returns_dict_keys(self):
        result = solve(8, seed=0)
        for key in ('solution', 'solved', 'generations', 'time_s'):
            assert key in result

    def test_n8_solves(self):
        found = any(solve(8, seed=s)['solved'] for s in range(5))
        assert found

    def test_solution_valid_when_solved(self):
        for seed in range(10):
            result = solve(8, seed=seed)
            if result['solved']:
                assert is_valid_solution(result['solution'])
                return
        pytest.skip("No solution found in 10 seeds (unexpected for GA with default params)")

    def test_n1_solves(self):
        result = solve(1, seed=0)
        assert result['solved'] is True
        assert is_valid_solution(result['solution'])

    def test_n4_solves(self):
        found = any(solve(4, seed=s)['solved'] for s in range(5))
        assert found

    def test_generations_nonnegative(self):
        result = solve(8, seed=0)
        assert result['generations'] >= 0

    def test_time_positive(self):
        result = solve(8, seed=0)
        assert result['time_s'] >= 0.0

    def test_reproducible_with_seed(self):
        r1 = solve(8, seed=42)
        r2 = solve(8, seed=42)
        assert r1['solved'] == r2['solved']
        assert r1['generations'] == r2['generations']

    def test_solution_none_when_not_solved(self):
        # Force failure: 0 generations, tiny population
        result = solve(8, pop_size=2, max_generations=0, seed=0)
        if not result['solved']:
            assert result['solution'] is None

    def test_solution_is_permutation(self):
        for seed in range(5):
            result = solve(8, seed=seed)
            if result['solved']:
                sol = result['solution']
                assert sorted(sol) == list(range(8))
                return
