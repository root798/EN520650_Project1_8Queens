"""
genetic_algorithm.py — Genetic Algorithm for the N-Queens problem.

Representation : permutation chromosome board[col] = row (all rows distinct).
                 Permutation encoding guarantees no row conflicts, so fitness
                 only penalises diagonal attacks.

Fitness        : max_diag_conflicts - diagonal_conflicts(board)
                 (higher is better; 0 diagonal conflicts = perfect solution)

Operators
---------
Selection      : tournament selection (size k=3)
Crossover      : Order Crossover (OX1) — preserves permutation validity
Mutation       : swap two random positions (swap mutation)

Returns
-------
dict with keys:
    'solution'     : list[int] | None
    'solved'       : bool
    'generations'  : int
    'time_s'       : float
"""

import random
import time
from typing import List, Optional, Tuple, Dict, Any

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from board import is_valid_solution


# ---------------------------------------------------------------------------
# Fitness
# ---------------------------------------------------------------------------

def _diagonal_conflicts(board: List[int]) -> int:
    """Count diagonal attack pairs (row conflicts impossible in permutation)."""
    n = len(board)
    conflicts = 0
    for i in range(n):
        for j in range(i + 1, n):
            if abs(board[i] - board[j]) == abs(i - j):
                conflicts += 1
    return conflicts


def _fitness(board: List[int]) -> int:
    """Higher is better. Max diagonal pairs = C(n,2)."""
    n = len(board)
    max_conflicts = n * (n - 1) // 2
    return max_conflicts - _diagonal_conflicts(board)


# ---------------------------------------------------------------------------
# Initialisation
# ---------------------------------------------------------------------------

def _random_permutation(n: int, rng: random.Random) -> List[int]:
    perm = list(range(n))
    rng.shuffle(perm)
    return perm


# ---------------------------------------------------------------------------
# Selection
# ---------------------------------------------------------------------------

def _tournament_select(
    population: List[List[int]],
    fitnesses: List[int],
    k: int,
    rng: random.Random,
) -> List[int]:
    candidates = rng.sample(range(len(population)), k)
    winner = max(candidates, key=lambda i: fitnesses[i])
    return population[winner][:]


# ---------------------------------------------------------------------------
# Crossover (Order Crossover OX1)
# ---------------------------------------------------------------------------

def _ox1(parent1: List[int], parent2: List[int], rng: random.Random) -> Tuple[List[int], List[int]]:
    n = len(parent1)
    a, b = sorted(rng.sample(range(n), 2))

    def _child(p1: List[int], p2: List[int]) -> List[int]:
        segment = p1[a:b + 1]
        remaining = [x for x in p2 if x not in segment]
        return remaining[:a] + segment + remaining[a:]

    return _child(parent1, parent2), _child(parent2, parent1)


# ---------------------------------------------------------------------------
# Mutation (swap)
# ---------------------------------------------------------------------------

def _swap_mutate(board: List[int], mutation_rate: float, rng: random.Random) -> List[int]:
    board = board[:]
    if rng.random() < mutation_rate:
        i, j = rng.sample(range(len(board)), 2)
        board[i], board[j] = board[j], board[i]
    return board


# ---------------------------------------------------------------------------
# Main solver
# ---------------------------------------------------------------------------

def solve(
    n: int = 8,
    pop_size: int = 200,
    max_generations: int = 5000,
    crossover_rate: float = 0.9,
    mutation_rate: float = 0.05,
    tournament_k: int = 3,
    elitism: int = 2,
    seed: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Solve N-Queens with a Genetic Algorithm.

    Parameters
    ----------
    n               : board size
    pop_size        : number of individuals in the population
    max_generations : stopping criterion
    crossover_rate  : probability of applying OX1 crossover
    mutation_rate   : probability of applying swap mutation per offspring
    tournament_k    : tournament size for selection
    elitism         : number of best individuals carried over unchanged
    seed            : random seed

    Returns
    -------
    dict with keys 'solution', 'solved', 'generations', 'time_s'
    """
    rng = random.Random(seed)
    max_fitness = n * (n - 1) // 2  # all pairs non-attacking

    population = [_random_permutation(n, rng) for _ in range(pop_size)]
    fitnesses = [_fitness(ind) for ind in population]

    t0 = time.perf_counter()

    for gen in range(max_generations):
        # Check for solution
        best_idx = max(range(pop_size), key=lambda i: fitnesses[i])
        if fitnesses[best_idx] == max_fitness:
            elapsed = time.perf_counter() - t0
            return {
                "solution": population[best_idx][:],
                "solved": True,
                "generations": gen,
                "time_s": elapsed,
            }

        # Elitism: carry top `elitism` individuals
        elite_indices = sorted(range(pop_size), key=lambda i: fitnesses[i], reverse=True)[:elitism]
        new_population = [population[i][:] for i in elite_indices]

        # Fill the rest via selection + crossover + mutation
        while len(new_population) < pop_size:
            p1 = _tournament_select(population, fitnesses, tournament_k, rng)
            p2 = _tournament_select(population, fitnesses, tournament_k, rng)

            if rng.random() < crossover_rate:
                c1, c2 = _ox1(p1, p2, rng)
            else:
                c1, c2 = p1[:], p2[:]

            c1 = _swap_mutate(c1, mutation_rate, rng)
            c2 = _swap_mutate(c2, mutation_rate, rng)
            new_population.append(c1)
            if len(new_population) < pop_size:
                new_population.append(c2)

        population = new_population
        fitnesses = [_fitness(ind) for ind in population]

    # Final check
    best_idx = max(range(pop_size), key=lambda i: fitnesses[i])
    solved = fitnesses[best_idx] == max_fitness
    elapsed = time.perf_counter() - t0
    return {
        "solution": population[best_idx][:] if solved else None,
        "solved": solved,
        "generations": max_generations,
        "time_s": elapsed,
    }
