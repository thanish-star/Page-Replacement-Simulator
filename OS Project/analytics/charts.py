"""
analytics/charts.py
--------------------
All chart generation. Requires: matplotlib, seaborn, numpy
Install with:  pip install matplotlib seaborn numpy
"""

import sys
import os

# ── Fix path ───────────────────────────────────────────────────────────────
THIS_DIR     = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(THIS_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
# ──────────────────────────────────────────────────────────────────────────

try:
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    import numpy as np
    import seaborn as sns
    CHARTS_AVAILABLE = True
except ImportError:
    CHARTS_AVAILABLE = False

ALGO_COLORS = {
    "fifo"    : "#5A5ABF",
    "lru"     : "#1D9E75",
    "lfu"     : "#BA7517",
    "optimal" : "#E24B4A",
}
ALGO_LABELS = {
    "fifo"    : "FIFO",
    "lru"     : "LRU",
    "lfu"     : "LFU",
    "optimal" : "Optimal",
}


def _base_style():
    plt.rcParams.update({
        "font.family"      : "DejaVu Sans",
        "axes.spines.top"  : False,
        "axes.spines.right": False,
        "axes.grid"        : True,
        "grid.alpha"       : 0.3,
        "grid.linestyle"   : "--",
        "figure.dpi"       : 110,
    })


def bar_chart_faults(results, save_path=None):
    """Bar chart: faults vs hits per algorithm."""
    _base_style()
    algos  = list(results.keys())
    faults = [results[a]["total_faults"] for a in algos]
    hits   = [results[a]["total_hits"]   for a in algos]
    colors = [ALGO_COLORS[a] for a in algos]
    labels = [ALGO_LABELS[a] for a in algos]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    x = np.arange(len(algos))
    w = 0.38

    bars_f = ax.bar(x - w/2, faults, width=w, color=colors,
                    alpha=0.88, edgecolor="white", linewidth=0.8,
                    label="Faults")
    bars_h = ax.bar(x + w/2, hits,   width=w, color=colors,
                    alpha=0.35, edgecolor="white", linewidth=0.8,
                    hatch="//", label="Hits")

    for bar in bars_f:
        ax.text(bar.get_x() + bar.get_width()/2,
                bar.get_height() + 0.1,
                str(int(bar.get_height())),
                ha="center", va="bottom",
                fontsize=11, fontweight="bold")
    for bar in bars_h:
        ax.text(bar.get_x() + bar.get_width()/2,
                bar.get_height() + 0.1,
                str(int(bar.get_height())),
                ha="center", va="bottom",
                fontsize=10, color="#555")

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=12)
    ax.set_ylabel("Count", fontsize=11)
    ax.set_title("Page Faults vs Hits per Algorithm",
                 fontsize=13, fontweight="bold", pad=12)

    legend_patches = [
        mpatches.Patch(color="#888", alpha=0.88, label="Faults"),
        mpatches.Patch(color="#888", alpha=0.35,
                       hatch="//", label="Hits"),
    ]
    ax.legend(handles=legend_patches, fontsize=10)
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    return fig


def line_chart_cumulative_faults(results, save_path=None):
    """Line chart: cumulative faults over time."""
    _base_style()
    styles  = ["-", "--", "-.", ":"]
    markers = ["o", "s", "^", "D"]

    fig, ax = plt.subplots(figsize=(9, 4.5))
    for idx, (algo, res) in enumerate(results.items()):
        steps  = [s["step"] + 1 for s in res["trace"]]
        faults = [s["faults"]   for s in res["trace"]]
        ax.plot(steps, faults,
                color     = ALGO_COLORS[algo],
                linestyle = styles[idx % 4],
                marker    = markers[idx % 4],
                markersize= 4, linewidth=2,
                label     = ALGO_LABELS[algo])

    ax.set_xlabel("Page Access Step", fontsize=11)
    ax.set_ylabel("Cumulative Faults",  fontsize=11)
    ax.set_title("Cumulative Page Faults Over Time",
                 fontsize=13, fontweight="bold", pad=12)
    ax.legend(fontsize=10)
    ax.yaxis.set_major_locator(plt.MaxNLocator(integer=True))
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    return fig


def heatmap_access_frequency(pages, save_path=None):
    """Heatmap: which pages are accessed at which steps."""
    _base_style()
    unique = sorted(set(pages))
    matrix = np.zeros((len(unique), len(pages)), dtype=int)
    idx_map = {p: i for i, p in enumerate(unique)}
    for step, page in enumerate(pages):
        matrix[idx_map[page], step] = 1

    fig, ax = plt.subplots(
        figsize=(max(8, len(pages) * 0.5),
                 max(3, len(unique) * 0.5 + 1)))
    sns.heatmap(matrix, ax=ax,
                xticklabels=[str(i+1) for i in range(len(pages))],
                yticklabels=[f"P{p}" for p in unique],
                cmap="Blues", linewidths=0.5,
                linecolor="white", cbar=False)
    ax.set_xlabel("Step",  fontsize=11)
    ax.set_ylabel("Page",  fontsize=11)
    ax.set_title("Page Access Pattern  (blue = accessed at that step)",
                 fontsize=12, fontweight="bold", pad=10)
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    return fig


def summary_table_figure(results, save_path=None):
    """Summary comparison table as a matplotlib figure."""
    _base_style()
    rows = []
    for algo, res in results.items():
        rows.append([
            ALGO_LABELS[algo],
            str(res["total_faults"]),
            str(res["total_hits"]),
            f"{res['hit_ratio']:.1%}",
            f"{res['fault_rate']:.1%}",
        ])
    min_f = min(int(r[1]) for r in rows)

    fig, ax = plt.subplots(figsize=(7, 2.5))
    ax.axis("off")
    col_labels = ["Algorithm", "Faults", "Hits", "Hit Ratio", "Fault Rate"]
    tbl = ax.table(cellText=rows, colLabels=col_labels,
                   cellLoc="center", loc="center")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(11)
    tbl.scale(1.2, 1.6)

    # Header styling
    for j in range(len(col_labels)):
        tbl[0, j].set_facecolor("#5A5ABF")
        tbl[0, j].set_text_props(color="white", fontweight="bold")

    # Highlight best row
    for i, row in enumerate(rows):
        if int(row[1]) == min_f:
            for j in range(len(col_labels)):
                tbl[i+1, j].set_facecolor("#E1F5EE")

    ax.set_title("Algorithm Comparison Summary",
                 fontsize=13, fontweight="bold", y=1.02)
    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, bbox_inches="tight")
    return fig