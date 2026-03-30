"""
plot_results.py — Generate plots and tables from benchmark results.

Usage
-----
    python scripts/plot_results.py

Reads
-----
results/raw/benchmark_raw.csv
results/processed/benchmark_summary.csv

Outputs (results/figures/)
--------------------------
success_rate.png       — bar chart of success rates
time_comparison.png    — box plot of solve times
iterations_comparison.png — box plot of iteration counts
summary_table.png      — rendered summary table
"""

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIGURES_DIR = ROOT / "results" / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    import numpy as np
except ImportError:
    print("matplotlib not found — install with: pip install matplotlib")
    sys.exit(1)

RAW_PATH = ROOT / "results" / "raw" / "benchmark_raw.csv"
SUMMARY_PATH = ROOT / "results" / "processed" / "benchmark_summary.csv"

COLORS = {
    "CSP":          "#4C72B0",
    "MinConflicts": "#DD8452",
    "SA":           "#55A868",
    "GA":           "#C44E52",
}

ALG_ORDER = ["CSP", "MinConflicts", "SA", "GA"]
ALG_LABELS = {
    "CSP":          "CSP\n(Backtracking)",
    "MinConflicts": "Min-\nConflicts",
    "SA":           "Simulated\nAnnealing",
    "GA":           "Genetic\nAlgorithm",
}


# ---------------------------------------------------------------------------
# Load data
# ---------------------------------------------------------------------------

def load_raw():
    rows = []
    with open(RAW_PATH) as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["solved"] = int(row["solved"])
            row["time_s"] = float(row["time_s"])
            row["iterations"] = float(row["iterations"])
            rows.append(row)
    return rows


def load_summary():
    rows = []
    with open(SUMMARY_PATH) as f:
        reader = csv.DictReader(f)
        for row in reader:
            for k in ("success_rate", "mean_time_s", "std_time_s",
                      "mean_iterations", "std_iterations"):
                row[k] = float(row[k])
            rows.append(row)
    return {r["algorithm"]: r for r in rows}


# ---------------------------------------------------------------------------
# Plot helpers
# ---------------------------------------------------------------------------

def _save(fig, name):
    path = FIGURES_DIR / name
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved: {path}")


# ---------------------------------------------------------------------------
# 1. Success rate bar chart
# ---------------------------------------------------------------------------

def plot_success_rate(summary):
    fig, ax = plt.subplots(figsize=(7, 4))
    algs = [a for a in ALG_ORDER if a in summary]
    rates = [summary[a]["success_rate"] * 100 for a in algs]
    colors = [COLORS[a] for a in algs]
    x = range(len(algs))
    bars = ax.bar(x, rates, color=colors, width=0.55, edgecolor="white", linewidth=0.8)
    ax.set_xticks(list(x))
    ax.set_xticklabels([ALG_LABELS[a] for a in algs], fontsize=10)
    ax.set_ylabel("Success Rate (%)", fontsize=11)
    ax.set_title("Success Rate across 30 Runs (N=8)", fontsize=12, fontweight="bold")
    ax.set_ylim(0, 110)
    ax.yaxis.grid(True, linestyle="--", alpha=0.6)
    ax.set_axisbelow(True)
    for bar, rate in zip(bars, rates):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.5,
                f"{rate:.0f}%", ha="center", va="bottom", fontsize=10)
    fig.tight_layout()
    _save(fig, "success_rate.png")


# ---------------------------------------------------------------------------
# 2. Solve time box plot
# ---------------------------------------------------------------------------

def plot_time_boxplot(raw_rows):
    data = {a: [] for a in ALG_ORDER}
    for r in raw_rows:
        if r["algorithm"] in data and r["solved"]:
            data[r["algorithm"]].append(r["time_s"] * 1000)  # ms

    algs = [a for a in ALG_ORDER if data[a]]
    plot_data = [data[a] for a in algs]

    fig, ax = plt.subplots(figsize=(7, 4))
    bp = ax.boxplot(plot_data, patch_artist=True, notch=False,
                    medianprops=dict(color="black", linewidth=1.5))
    for patch, alg in zip(bp["boxes"], algs):
        patch.set_facecolor(COLORS[alg])
        patch.set_alpha(0.8)
    ax.set_xticks(range(1, len(algs) + 1))
    ax.set_xticklabels([ALG_LABELS[a] for a in algs], fontsize=10)
    ax.set_ylabel("Solve Time (ms)", fontsize=11)
    ax.set_title("Solve Time Distribution (successful runs, N=8)", fontsize=12, fontweight="bold")
    ax.yaxis.grid(True, linestyle="--", alpha=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout()
    _save(fig, "time_comparison.png")


# ---------------------------------------------------------------------------
# 3. Iterations box plot
# ---------------------------------------------------------------------------

def plot_iterations_boxplot(raw_rows):
    data = {a: [] for a in ALG_ORDER}
    for r in raw_rows:
        if r["algorithm"] in data and r["solved"]:
            data[r["algorithm"]].append(r["iterations"])

    algs = [a for a in ALG_ORDER if data[a]]
    plot_data = [data[a] for a in algs]

    fig, ax = plt.subplots(figsize=(7, 4))
    bp = ax.boxplot(plot_data, patch_artist=True, notch=False,
                    medianprops=dict(color="black", linewidth=1.5))
    for patch, alg in zip(bp["boxes"], algs):
        patch.set_facecolor(COLORS[alg])
        patch.set_alpha(0.8)
    ax.set_xticks(range(1, len(algs) + 1))
    ax.set_xticklabels([ALG_LABELS[a] for a in algs], fontsize=10)
    ax.set_ylabel("Iterations", fontsize=11)
    ax.set_title("Iteration Count Distribution (successful runs, N=8)", fontsize=12, fontweight="bold")
    ax.yaxis.grid(True, linestyle="--", alpha=0.6)
    ax.set_axisbelow(True)
    fig.tight_layout()
    _save(fig, "iterations_comparison.png")


# ---------------------------------------------------------------------------
# 4. Summary table figure
# ---------------------------------------------------------------------------

def plot_summary_table(summary):
    algs = [a for a in ALG_ORDER if a in summary]
    col_labels = ["Algorithm", "Success Rate", "Mean Time (ms)", "Std Time (ms)",
                  "Mean Iters", "Std Iters"]
    table_data = []
    for a in algs:
        s = summary[a]
        table_data.append([
            a,
            f"{s['success_rate']*100:.1f}%",
            f"{s['mean_time_s']*1000:.3f}",
            f"{s['std_time_s']*1000:.3f}",
            f"{s['mean_iterations']:.1f}",
            f"{s['std_iterations']:.1f}",
        ])

    fig, ax = plt.subplots(figsize=(10, 2.2))
    ax.axis("off")
    tbl = ax.table(
        cellText=table_data,
        colLabels=col_labels,
        cellLoc="center",
        loc="center",
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(10)
    tbl.scale(1.0, 1.6)
    for (row, col), cell in tbl.get_celld().items():
        if row == 0:
            cell.set_facecolor("#2C3E50")
            cell.set_text_props(color="white", fontweight="bold")
        elif row % 2 == 0:
            cell.set_facecolor("#EAF0FB")
        cell.set_edgecolor("#CCCCCC")
    ax.set_title("Benchmark Summary — N=8, 30 Runs", fontsize=12,
                 fontweight="bold", pad=12)
    fig.tight_layout()
    _save(fig, "summary_table.png")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("Loading results...")
    raw_rows = load_raw()
    summary = load_summary()

    print("Generating figures...")
    plot_success_rate(summary)
    plot_time_boxplot(raw_rows)
    plot_iterations_boxplot(raw_rows)
    plot_summary_table(summary)
    print("Done. Figures saved to results/figures/")


if __name__ == "__main__":
    main()
