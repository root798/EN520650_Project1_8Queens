# EN.520.650 — Project 1: Solving the 8-Queens Problem
**Spring 2026**

---

## 1. Introduction

The 8-Queens problem asks for a placement of eight queens on an 8×8 chessboard such that no two queens attack each other — i.e., no two share a row, column, or diagonal. It is a classic benchmark for constraint-satisfaction and combinatorial-search algorithms because its solution space is large enough to expose algorithmic differences while remaining tractable for exact solvers.

This report compares four methods:

| # | Method | Category |
|---|--------|----------|
| 1 | CSP Backtracking with Forward Checking + LCV | Systematic search |
| 2 | Min-Conflicts | Constraint-repair local search |
| 3 | Simulated Annealing (SA) | Stochastic local search |
| 4 | Genetic Algorithm (GA) | Evolutionary computation |

All algorithms are implemented from scratch in Python (no external CSP or search libraries).

---

## 2. Methods

### 2.1 Board Representation

A board is encoded as a list `board[col] = row` of length N. This **column-indexed** representation eliminates column conflicts by construction, reducing the effective search space from 8⁸ = 16,777,216 to 8! = 40,320 for permutation-based methods.

Conflict counting (`src/board.py`) scans all O(N²) column pairs and checks for row or diagonal attacks. A per-queen version enables O(N) incremental cost updates needed by local-search methods.

### 2.2 CSP Backtracking (`src/csp_backtracking.py`)

The CSP formulation assigns queens column-by-column. Each variable is a column; its domain is the set of rows not yet attacked.

**Heuristics applied:**

- **Forward Checking (FC):** After placing a queen at `(col, row)`, the rows `row`, `row ± dist` are pruned from each future column's domain. If any domain empties, the branch is immediately abandoned.
- **Least Constraining Value (LCV):** Within a column, rows are tried in ascending order of the number of values they eliminate from future domains. This reduces the probability of an early dead-end.
- **Variable ordering:** For N-Queens, the natural left-to-right column order is optimal because all columns are symmetric before any assignment; MRV would produce the same ordering.

The combination of FC + LCV finds the first 8-Queens solution in exactly **47 node expansions**, demonstrating strong pruning.

### 2.3 Min-Conflicts (`src/min_conflicts.py`)

Min-Conflicts initialises a random complete assignment, then iteratively repairs violations:

1. Select a conflicted column uniformly at random.
2. Move its queen to the row that minimises the number of attacking pairs for that column (ties broken randomly).
3. Repeat until no conflicts remain or the step budget is exhausted.

This is a greedy stochastic repair heuristic. Its average-case performance on N-Queens is near-linear in N (Minton et al., 1992), though it can reach local minima with small probability. In our experiments, 6.67% of runs hit the 1,000-step limit.

### 2.4 Simulated Annealing (`src/simulated_annealing.py`)

SA maintains a complete random assignment and perturbs it by moving one queen to a random different row. Worsening moves are accepted with probability exp(−Δ/T), where T follows a geometric cooling schedule T_k = T₀ · αᵏ.

**Parameters used:** T₀ = 2.0, α = 0.9995, T_min = 0.01. If the schedule ends without a solution, a restart is triggered (up to 50 restarts). SA achieved 100% success across 30 runs.

### 2.5 Genetic Algorithm (`src/genetic_algorithm.py`)

The GA evolves a population of **permutation chromosomes** (row values are a permutation of 0..N−1), which guarantees no row conflicts and lets fitness focus exclusively on diagonal attacks.

**Design choices:**

- **Fitness:** `C(N,2) − diagonal_conflicts` (maximise).
- **Selection:** Tournament selection (k = 3).
- **Crossover:** Order Crossover (OX1) preserves permutation validity.
- **Mutation:** Swap two random positions (rate = 0.05).
- **Elitism:** Top 2 individuals are copied unchanged to the next generation.
- **Population size:** 200; max generations: 5,000.

In practice, the GA found solutions in ≤ 7 generations for all seeds, reflecting that permutation encoding drastically limits the feasible (but non-optimal) region.

---

## 3. Experimental Setup

- **Board size:** N = 8
- **Runs per algorithm:** 30
- **Seeds:** 0–29 (deterministic; CSP is seed-independent)
- **Machine:** Apple M-series (macOS 14), Python 3.9
- **Metrics:** success rate, wall-clock time, iteration count

---

## 4. Results

### 4.1 Summary Table

| Algorithm | Success Rate | Mean Time (ms) | Std Time (ms) | Mean Iters | Std Iters |
|-----------|:---:|---:|---:|---:|---:|
| CSP | **100%** | 0.450 | 0.010 | 47.0 | 0.0 |
| Min-Conflicts | 93.3% | 1.320 | 3.220 | 100.9 | 248.1 |
| Simulated Annealing | **100%** | 10.160 | 4.140 | 2777.4 | 1141.0 |
| Genetic Algorithm | **100%** | 1.740 | 1.720 | 1.5 | 1.5 |

*(See `results/figures/summary_table.png` for the rendered table.)*

### 4.2 Success Rate

CSP, SA, and GA all achieved 100% success. Min-Conflicts failed on 2/30 runs (6.7%) due to local-minima plateaus within the 1,000-step limit; increasing the budget or adding random restarts would close this gap.

### 4.3 Solve Time

CSP is the fastest by mean time (0.45 ms), benefiting from aggressive pruning. The GA is second (1.74 ms mean) because permutation encoding pre-eliminates the vast majority of conflicts. Min-Conflicts has a comparable mean but high variance — most runs finish in under 1 ms, but the rare plateaued run takes ~13 ms. SA is the slowest (10 ms mean) because it evaluates thousands of candidate moves under a cooling schedule.

### 4.4 Iteration Count

CSP requires a fixed 47 node expansions (deterministic for a given N). The GA converges in under 10 generations on average — far fewer than SA's ~2,800 steps — because OX1 crossover efficiently recombines diagonal-conflict-free partial orderings. SA's high iteration count reflects its coarse move operator (random queen relocation rather than targeted repair).

---

## 5. Discussion

### When to prefer each method

| Scenario | Recommended method |
|---|---|
| Need provably complete / all solutions | CSP |
| Fast single solution, small N | CSP or GA |
| Very large N (hundreds of queens) | Min-Conflicts (near-linear average) |
| Unknown objective landscape | SA |
| Rich crossover structure / permutation domain | GA |

### Observations

1. **Representation matters more than algorithm.** The GA's permutation encoding pre-solves the row-conflict half of the problem, making its effective search trivially fast for N=8. The same insight drives the column-indexed board used by all methods here.

2. **CSP's determinism is a feature.** Its fixed 47-node trace is reproducible and auditable — important if one solution is sufficient and trust in the answer matters.

3. **Min-Conflicts' local-minima risk scales with N.** For small N it is rarely a problem; for large N (N ≈ 1,000+) random restarts are essential to maintain near-linear empirical performance.

4. **SA's slow runtime is not a quality deficit.** SA explored 2,777 moves on average but found a solution 100% of the time, demonstrating the value of the acceptance probability for escaping local minima that trap greedy methods.

---

## 6. Conclusion

All four methods solve the 8-Queens problem reliably. CSP backtracking with forward checking and LCV is the most efficient exact method, requiring only 47 node expansions per run. Permutation-encoded genetic algorithms are surprisingly competitive, converging in just a few generations. Min-Conflicts is the fastest per step but susceptible to local minima. Simulated Annealing is the most robust to rugged landscapes at the cost of higher runtime.

---

## References

1. Minton, S., Johnston, M. D., Philips, A. B., & Laird, P. (1992). Minimizing conflicts: a heuristic repair method for constraint satisfaction and scheduling problems. *Artificial Intelligence*, 58(1–3), 161–205.
2. Russell, S., & Norvig, P. (2020). *Artificial Intelligence: A Modern Approach* (4th ed.). Pearson.
3. Goldberg, D. E. (1989). *Genetic Algorithms in Search, Optimization, and Machine Learning*. Addison-Wesley.
4. Kirkpatrick, S., Gelatt, C. D., & Vecchi, M. P. (1983). Optimization by simulated annealing. *Science*, 220(4598), 671–680.
