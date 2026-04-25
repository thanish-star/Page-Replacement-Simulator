"""
analytics/dashboard.py
-----------------------
High-level dashboard controller.
Calls all chart functions and lays them out in a single
multi-panel figure, or exports them individually.
"""

import os
import matplotlib.pyplot as plt
from analytics.charts import (
    bar_chart_faults,
    line_chart_cumulative_faults,
    heatmap_access_frequency,
    summary_table_figure,
)


def export_all_charts(results: dict, pages: list[int], output_dir: str = "assets") -> list[str]:
    """
    Generate and save all four charts to the output directory.

    Args:
        results    : Output from simulator.run_all()
        pages      : The original page reference string
        output_dir : Folder to save PNG files into

    Returns:
        List of saved file paths.
    """
    os.makedirs(output_dir, exist_ok=True)
    paths = []

    chart_map = [
        ("bar_chart.png",      bar_chart_faults,              {"results": results}),
        ("line_chart.png",     line_chart_cumulative_faults,  {"results": results}),
        ("heatmap.png",        heatmap_access_frequency,      {"pages": pages}),
        ("summary_table.png",  summary_table_figure,          {"results": results}),
    ]

    for filename, fn, kwargs in chart_map:
        path = os.path.join(output_dir, filename)
        fig  = fn(**kwargs, save_path=path)
        plt.close(fig)
        paths.append(path)
        print(f"  Saved → {path}")

    return paths


def show_full_dashboard(results: dict, pages: list[int]) -> None:
    """
    Display all charts in a single 2×2 matplotlib figure window.

    Args:
        results : Output from simulator.run_all()
        pages   : The original page reference string
    """
    from analytics.charts import (
        ALGO_COLORS, ALGO_LABELS,
        _apply_base_style,
    )
    import numpy as np
    import seaborn as sns
    import matplotlib.patches as mpatches

    _apply_base_style()
    fig = plt.figure(figsize=(14, 10))
    fig.suptitle("Page Replacement Algorithm Dashboard", fontsize=15, fontweight="bold", y=0.98)

    # ── Panel 1: Bar chart (top-left) ────────────────────────────────────────
    ax1 = fig.add_subplot(2, 2, 1)
    algos  = list(results.keys())
    faults = [results[a]["total_faults"] for a in algos]
    hits   = [results[a]["total_hits"]   for a in algos]
    colors = [ALGO_COLORS[a] for a in algos]
    labels = [ALGO_LABELS[a] for a in algos]
    x = np.arange(len(algos))
    w = 0.38
    bars_f = ax1.bar(x - w/2, faults, width=w, color=colors, alpha=0.85, edgecolor="white")
    bars_h = ax1.bar(x + w/2, hits,   width=w, color=colors, alpha=0.35, edgecolor="white", hatch="//")
    for bar in bars_f:
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                 str(int(bar.get_height())), ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax1.set_xticks(x); ax1.set_xticklabels(labels, fontsize=10)
    ax1.set_title("Faults vs Hits", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Count")

    # ── Panel 2: Line chart (top-right) ──────────────────────────────────────
    ax2 = fig.add_subplot(2, 2, 2)
    line_styles = ["-", "--", "-.", ":"]
    markers     = ["o", "s", "^", "D"]
    for idx, (algo, res) in enumerate(results.items()):
        steps  = [s["step"] + 1 for s in res["trace"]]
        cfaults= [s["faults"]   for s in res["trace"]]
        ax2.plot(steps, cfaults, color=ALGO_COLORS[algo],
                 linestyle=line_styles[idx], marker=markers[idx],
                 markersize=3, linewidth=1.8, label=ALGO_LABELS[algo])
    ax2.set_xlabel("Step"); ax2.set_ylabel("Cumulative Faults")
    ax2.set_title("Cumulative Faults Over Time", fontsize=11, fontweight="bold")
    ax2.legend(fontsize=9)

    # ── Panel 3: Heatmap (bottom-left) ───────────────────────────────────────
    ax3 = fig.add_subplot(2, 2, 3)
    unique_pages = sorted(set(pages))
    matrix = np.zeros((len(unique_pages), len(pages)), dtype=int)
    page_idx_map = {p: i for i, p in enumerate(unique_pages)}
    for step, pg in enumerate(pages):
        matrix[page_idx_map[pg], step] = 1
    sns.heatmap(matrix, ax=ax3, xticklabels=[str(i+1) for i in range(len(pages))],
                yticklabels=[f"P{p}" for p in unique_pages],
                cmap="Blues", linewidths=0.4, linecolor="white", cbar=False)
    ax3.set_xlabel("Step"); ax3.set_ylabel("Page")
    ax3.set_title("Access Pattern Heatmap", fontsize=11, fontweight="bold")

    # ── Panel 4: Summary table (bottom-right) ─────────────────────────────────
    ax4 = fig.add_subplot(2, 2, 4)
    ax4.axis("off")
    rows = []
    min_faults = min(results[a]["total_faults"] for a in results)
    for algo, res in results.items():
        rows.append([
            ALGO_LABELS[algo],
            str(res["total_faults"]),
            str(res["total_hits"]),
            f"{res['hit_ratio']:.1%}",
            f"{res['fault_rate']:.1%}",
        ])
    col_labels = ["Algorithm", "Faults", "Hits", "Hit Ratio", "Fault Rate"]
    table = ax4.table(cellText=rows, colLabels=col_labels, cellLoc="center", loc="center")
    table.auto_set_font_size(False); table.set_fontsize(9); table.scale(1.1, 1.5)
    for j in range(len(col_labels)):
        table[0, j].set_facecolor("#5A5ABF")
        table[0, j].set_text_props(color="white", fontweight="bold")
    for i, row in enumerate(rows):
        if int(row[1]) == min_faults:
            for j in range(len(col_labels)):
                table[i+1, j].set_facecolor("#E1F5EE")
    ax4.set_title("Summary", fontsize=11, fontweight="bold")

    fig.tight_layout(rect=[0, 0, 1, 0.96])
    plt.show()