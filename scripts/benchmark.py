"""
benchmark.py — Run all four 8-Queens solvers and save results.

Usage
-----
    python scripts/benchmark.py [--n N] [--runs R] [--seed S]

Outputs
-------
results/raw/benchmark_raw.csv      — one row per (algorithm, run)
results/processed/benchmark_summary.csv  — mean/std/success_rate per algorithm
"""

import argparse
import csv
import json
import os
import sys
import time
from pathlib import Path

# Allow importing from src/
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import csp_backtracking
import min_conflicts
import simulated_annealing
import genetic_algorithm

RAW_DIR = ROOT / "results" / "raw"
PROC_DIR = ROOT / "results" / "processed"
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROC_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Algorithm wrappers — normalise return keys
# ---------------------------------------------------------------------------

def run_csp(n, seed):
    r = csp_backtracking.solve(n)
    return {
        "algorithm": "CSP",
        "solved": int(r["solved"]),
        "time_s": r["time_s"],
        "iterations": r["nodes"],
        "extra": r["backtracks"],
        "extra_label": "backtracks",
    }


def run_mc(n, seed):
    r = min_conflicts.solve(n, seed=seed)
    return {
        "algorithm": "MinConflicts",
        "solved": int(r["solved"]),
        "time_s": r["time_s"],
        "iterations": r["steps"],
        "extra": 0,
        "extra_label": "",
    }


def run_sa(n, seed):
    r = simulated_annealing.solve(n, seed=seed)
    return {
        "algorithm": "SA",
        "solved": int(r["solved"]),
        "time_s": r["time_s"],
        "iterations": r["steps"],
        "extra": r["restarts"],
        "extra_label": "restarts",
    }


def run_ga(n, seed):
    r = genetic_algorithm.solve(n, seed=seed)
    return {
        "algorithm": "GA",
        "solved": int(r["solved"]),
        "time_s": r["time_s"],
        "iterations": r["generations"],
        "extra": 0,
        "extra_label": "",
    }


RUNNERS = [run_csp, run_mc, run_sa, run_ga]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Benchmark 8-Queens solvers")
    parser.add_argument("--n", type=int, default=8, help="Board size (default 8)")
    parser.add_argument("--runs", type=int, default=30, help="Runs per algorithm (default 30)")
    parser.add_argument("--seed", type=int, default=0, help="Base random seed (default 0)")
    args = parser.parse_args()

    n, runs, base_seed = args.n, args.runs, args.seed
    print(f"Benchmarking N={n}, {runs} runs per algorithm, base_seed={base_seed}")

    raw_rows = []
    for runner in RUNNERS:
        for i in range(runs):
            seed = base_seed + i
            row = runner(n, seed)
            row["run"] = i
            row["n"] = n
            raw_rows.append(row)
            status = "OK" if row["solved"] else "FAIL"
            print(f"  {row['algorithm']:14s} run {i:3d}  [{status}]  "
                  f"time={row['time_s']:.4f}s  iters={row['iterations']}")

    # --- Raw CSV ---
    raw_path = RAW_DIR / "benchmark_raw.csv"
    fieldnames = ["algorithm", "n", "run", "solved", "time_s", "iterations", "extra", "extra_label"]
    with open(raw_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(raw_rows)
    print(f"\nRaw results -> {raw_path}")

    # --- Summary CSV ---
    from collections import defaultdict
    import statistics

    grouped: dict = defaultdict(list)
    for row in raw_rows:
        grouped[row["algorithm"]].append(row)

    summary_rows = []
    for alg, rows in grouped.items():
        times = [r["time_s"] for r in rows]
        iters = [r["iterations"] for r in rows]
        successes = [r["solved"] for r in rows]
        summary_rows.append({
            "algorithm": alg,
            "n": n,
            "runs": len(rows),
            "success_rate": sum(successes) / len(successes),
            "mean_time_s": statistics.mean(times),
            "std_time_s": statistics.stdev(times) if len(times) > 1 else 0.0,
            "mean_iterations": statistics.mean(iters),
            "std_iterations": statistics.stdev(iters) if len(iters) > 1 else 0.0,
        })

    summary_path = PROC_DIR / "benchmark_summary.csv"
    summary_fields = [
        "algorithm", "n", "runs", "success_rate",
        "mean_time_s", "std_time_s", "mean_iterations", "std_iterations",
    ]
    with open(summary_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=summary_fields)
        writer.writeheader()
        writer.writerows(summary_rows)
    print(f"Summary results -> {summary_path}")

    # Pretty-print table
    print("\n" + "=" * 72)
    print(f"{'Algorithm':<16} {'Success':>8} {'Mean Time(s)':>13} {'Std Time':>10} "
          f"{'Mean Iters':>11} {'Std Iters':>10}")
    print("-" * 72)
    for r in summary_rows:
        print(f"{r['algorithm']:<16} {r['success_rate']:>8.2%} "
              f"{r['mean_time_s']:>13.5f} {r['std_time_s']:>10.5f} "
              f"{r['mean_iterations']:>11.1f} {r['std_iterations']:>10.1f}")
    print("=" * 72)


if __name__ == "__main__":
    main()
