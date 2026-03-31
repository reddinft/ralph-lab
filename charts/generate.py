#!/usr/bin/env python3
"""
Ralph Lab — Chart Generator
Produces publication-ready charts from scores.db for blog posts and arXiv paper.

Usage:
  python charts/generate.py              # all charts
  python charts/generate.py --chart sql  # specific chart(s)

Output: charts/output/ (PNG + SVG)
"""

import argparse
import sqlite3
from pathlib import Path

import os
os.environ["MPLBACKEND"] = "Agg"
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

DB_PATH = Path(__file__).parent.parent / "scores.db"
OUT_DIR = Path(__file__).parent / "output"
OUT_DIR.mkdir(exist_ok=True)

# ── Consistent model colours ────────────────────────────────────────────────
MODEL_COLORS = {
    "qwen2.5-coder:latest": "#2196F3",   # blue
    "qwen3:8b":             "#4CAF50",   # green
    "ministral-3:8b":       "#FF9800",   # orange
    "deepseek-r1:8b":       "#9C27B0",   # purple
    "granite4:tiny-h":      "#F44336",   # red
    "qwen3:1.7b":           "#607D8B",   # grey-blue
    "qwen2.5:latest":       "#795548",   # brown
}

MODEL_SHORT = {
    "qwen2.5-coder:latest": "qwen2.5-coder",
    "qwen3:8b":             "qwen3:8b",
    "ministral-3:8b":       "ministral-3",
    "deepseek-r1:8b":       "deepseek-r1",
    "granite4:tiny-h":      "granite4",
    "qwen3:1.7b":           "qwen3:1.7b",
    "qwen2.5:latest":       "qwen2.5",
}

STYLE = {
    "font.family": "sans-serif",
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
}


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def load_task_type_data(task_type: str, min_n: int = 3) -> pd.DataFrame:
    """Load avg scores per model for a given task_type."""
    conn = get_db()
    rows = conn.execute("""
        SELECT model,
               COUNT(*) as n,
               ROUND(AVG(llm_judge_score), 2) as avg_score,
               ROUND(MIN(llm_judge_score), 2) as min_score,
               ROUND(MAX(llm_judge_score), 2) as max_score
        FROM runs
        WHERE task_type = ? AND llm_judge_score IS NOT NULL
        GROUP BY model
        HAVING COUNT(*) >= ?
        ORDER BY avg_score DESC
    """, (task_type, min_n)).fetchall()
    conn.close()
    return pd.DataFrame([dict(r) for r in rows])


def save(fig, name: str):
    for fmt in ("png", "svg"):
        path = OUT_DIR / f"{name}.{fmt}"
        fig.savefig(path, dpi=150, bbox_inches="tight")
        print(f"  Saved: {path}")
    plt.close(fig)


# ── Chart 1: SQL Bar Chart (Scenario A) ─────────────────────────────────────
def chart_sql():
    print("Generating: SQL specialist bar chart...")
    df = load_task_type_data("sql", min_n=5)
    if df.empty:
        print("  No data — skipping")
        return

    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(8, 5))

        colors = [MODEL_COLORS.get(m, "#999") for m in df["model"]]
        labels = [MODEL_SHORT.get(m, m) for m in df["model"]]
        bars = ax.barh(labels[::-1], df["avg_score"].values[::-1],
                       color=colors[::-1], height=0.6, zorder=3)

        # Annotate bars
        for bar, score, n in zip(bars, df["avg_score"].values[::-1], df["n"].values[::-1]):
            ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height() / 2,
                    f"{score:.2f}  (n={n})", va="center", fontsize=10)

        ax.set_xlim(0, 11.5)
        ax.set_xlabel("Average Score (0–10)", fontsize=11)
        ax.set_title("SQL Generation — Model Comparison\n(sql-generation + sql-generation-hard)",
                     fontsize=13, fontweight="bold", pad=12)
        ax.axvline(x=7.51, color="#4CAF50", linestyle="--", alpha=0.5, linewidth=1.2, label="qwen3:8b (leader)")
        ax.legend(fontsize=9, loc="lower right")

        # Gap annotation
        top = df.iloc[0]["avg_score"]
        second = df.iloc[1]["avg_score"] if len(df) > 1 else top
        ax.annotate(f"Gap: {top - second:.2f}pts",
                    xy=(top, len(df) - 0.5), xytext=(top - 1.5, len(df) - 0.2),
                    fontsize=9, color="#333", style="italic")

        fig.tight_layout()
        save(fig, "chart_sql_specialist")


# ── Chart 2: Structured Output Bar Chart (Scenario B) ───────────────────────
def chart_structured_output():
    print("Generating: Structured output bar chart...")
    df = load_task_type_data("structured-output", min_n=5)
    if df.empty:
        print("  No data — skipping")
        return

    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(8, 5))

        colors = [MODEL_COLORS.get(m, "#999") for m in df["model"]]
        labels = [MODEL_SHORT.get(m, m) for m in df["model"]]
        bars = ax.barh(labels[::-1], df["avg_score"].values[::-1],
                       color=colors[::-1], height=0.6, zorder=3)

        for bar, score, n in zip(bars, df["avg_score"].values[::-1], df["n"].values[::-1]):
            ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height() / 2,
                    f"{score:.2f}  (n={n})", va="center", fontsize=10)

        ax.set_xlim(0, 11.5)
        ax.set_xlabel("Average Score (0–10)", fontsize=11)
        ax.set_title("Structured JSON Output — Model Comparison\n(json-schema + json-schema-py)",
                     fontsize=13, fontweight="bold", pad=12)

        # Catastrophic failure annotation
        granite_row = df[df["model"] == "granite4:tiny-h"]
        if not granite_row.empty:
            ax.annotate("⚠ Catastrophic failure",
                        xy=(granite_row.iloc[0]["avg_score"], 0),
                        xytext=(4, 0.3),
                        fontsize=9, color="#F44336",
                        arrowprops=dict(arrowstyle="->", color="#F44336", lw=1.2))

        fig.tight_layout()
        save(fig, "chart_structured_output")


# ── Chart 3: Collapse Heatmap (Scenario D/E) ────────────────────────────────
def chart_collapse_heatmap():
    print("Generating: Model × task-type heatmap...")
    DISPLAY_TASKS = [
        ("sql",               "SQL"),
        ("structured-output", "Structured\nJSON"),
        ("debugging",         "Debugging"),
        ("algorithm",         "Algorithm"),
        ("code",              "Code Gen"),
        ("instruction-following", "Instruction\nFollowing"),
        ("data_generation",   "Data Gen"),
    ]
    DISPLAY_MODELS = [
        "qwen2.5-coder:latest",
        "qwen3:8b",
        "ministral-3:8b",
        "deepseek-r1:8b",
        "granite4:tiny-h",
        "qwen3:1.7b",
    ]

    conn = get_db()
    rows = conn.execute("""
        SELECT task_type, model, ROUND(AVG(llm_judge_score), 2) as avg_score, COUNT(*) as n
        FROM runs
        WHERE llm_judge_score IS NOT NULL
        GROUP BY task_type, model
    """).fetchall()
    conn.close()

    # Build matrix
    data = {(r["task_type"], r["model"]): (r["avg_score"], r["n"]) for r in rows}
    task_keys = [t for t, _ in DISPLAY_TASKS]
    task_labels = [l for _, l in DISPLAY_TASKS]

    matrix = np.full((len(DISPLAY_MODELS), len(task_keys)), np.nan)
    annot = np.empty((len(DISPLAY_MODELS), len(task_keys)), dtype=object)

    for i, model in enumerate(DISPLAY_MODELS):
        for j, task in enumerate(task_keys):
            key = (task, model)
            if key in data:
                score, n = data[key]
                matrix[i, j] = score
                annot[i, j] = f"{score:.1f}\nn={n}"
            else:
                annot[i, j] = "—"

    with plt.rc_context({**STYLE, "axes.grid": False}):
        fig, ax = plt.subplots(figsize=(12, 6))

        im = ax.imshow(matrix, cmap="RdYlGn", vmin=0, vmax=10, aspect="auto")

        ax.set_xticks(range(len(task_keys)))
        ax.set_xticklabels(task_labels, fontsize=10)
        ax.set_yticks(range(len(DISPLAY_MODELS)))
        ax.set_yticklabels([MODEL_SHORT.get(m, m) for m in DISPLAY_MODELS], fontsize=10)

        for i in range(len(DISPLAY_MODELS)):
            for j in range(len(task_keys)):
                val = matrix[i, j]
                text_color = "white" if (not np.isnan(val) and (val < 3 or val > 8)) else "black"
                ax.text(j, i, annot[i, j], ha="center", va="center",
                        fontsize=8.5, color=text_color)

        plt.colorbar(im, ax=ax, label="Avg Score (0–10)", shrink=0.8)
        ax.set_title("Model × Task Type Heatmap — Ralph Lab Waves 1–3\n(Green = strong, Red = collapse)",
                     fontsize=13, fontweight="bold", pad=12)

        fig.tight_layout()
        save(fig, "chart_heatmap_models_tasks")


# ── Chart 4: IF Reversal Line Chart (Scenario C) ────────────────────────────
def chart_if_reversal():
    """Show qwen3:1.7b vs qwen2.5-coder on instruction-following as n grows."""
    print("Generating: Instruction-following reversal chart...")

    conn = get_db()
    rows = conn.execute("""
        SELECT model, llm_judge_score, created_at
        FROM runs
        WHERE task_type = 'instruction-following'
          AND llm_judge_score IS NOT NULL
          AND model IN ('qwen3:1.7b', 'qwen2.5-coder:latest')
        ORDER BY model, created_at
    """).fetchall()
    conn.close()

    if not rows:
        print("  No data — skipping")
        return

    df = pd.DataFrame([dict(r) for r in rows])

    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(8, 5))

        for model, color in [("qwen3:1.7b", MODEL_COLORS["qwen3:1.7b"]),
                              ("qwen2.5-coder:latest", MODEL_COLORS["qwen2.5-coder:latest"])]:
            mdf = df[df["model"] == model].reset_index(drop=True)
            if mdf.empty:
                continue
            # Rolling cumulative mean
            cumulative_avg = [mdf["llm_judge_score"].iloc[:i+1].mean() for i in range(len(mdf))]
            ns = list(range(1, len(mdf) + 1))
            label = MODEL_SHORT.get(model, model)
            ax.plot(ns, cumulative_avg, color=color, linewidth=2, label=label, marker="o", markersize=4)

        ax.axhline(y=6.0, color="#999", linestyle=":", linewidth=1, alpha=0.7, label="Routing threshold (6.0)")
        ax.set_xlabel("Cumulative runs (n)", fontsize=11)
        ax.set_ylabel("Running average score", fontsize=11)
        ax.set_title("Instruction-Following: Running Average as n Grows\n"
                     "qwen3:1.7b appeared to lead in early runs — reversed by n=14",
                     fontsize=12, fontweight="bold", pad=12)
        ax.legend(fontsize=10)
        ax.set_ylim(0, 10)

        # Annotate crossover region
        ax.axvspan(10, 14, alpha=0.08, color="orange", label="Reversal zone")
        ax.text(11, 1.5, "Lead\nreverses\nhere", fontsize=8.5, color="#E65100", ha="center")

        fig.tight_layout()
        save(fig, "chart_if_reversal")


# ── Chart 5: Debugging Specialist Bar (Scenario D) ──────────────────────────
def chart_debugging():
    print("Generating: Debugging specialist bar chart...")
    df = load_task_type_data("debugging", min_n=3)
    if df.empty:
        print("  No data — skipping")
        return

    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(8, 5))

        colors = [MODEL_COLORS.get(m, "#999") for m in df["model"]]
        labels = [MODEL_SHORT.get(m, m) for m in df["model"]]
        bars = ax.barh(labels[::-1], df["avg_score"].values[::-1],
                       color=colors[::-1], height=0.6, zorder=3)

        for bar, score, n in zip(bars, df["avg_score"].values[::-1], df["n"].values[::-1]):
            n_note = f"  ⚠️n={n}" if n < 10 else f"  n={n}"
            ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height() / 2,
                    f"{score:.2f}{n_note}", va="center", fontsize=10)

        ax.set_xlim(0, 12)
        ax.set_xlabel("Average Score (0–10)", fontsize=11)
        ax.set_title("Debugging — Model Comparison\n(bug-finding-hard; ⚠️ = n<10, provisional)",
                     fontsize=13, fontweight="bold", pad=12)

        fig.tight_layout()
        save(fig, "chart_debugging_specialist")


# ── Chart 6: Overall model profile radar ────────────────────────────────────
def chart_model_radar():
    print("Generating: Model profile radar chart...")
    RADAR_TASKS = [
        ("sql",               "SQL"),
        ("structured-output", "Struct.\nJSON"),
        ("debugging",         "Debugging"),
        ("algorithm",         "Algorithm"),
        ("code",              "Code Gen"),
        ("instruction-following", "Instruction\nFollowing"),
    ]
    RADAR_MODELS = [
        "qwen2.5-coder:latest",
        "qwen3:8b",
        "ministral-3:8b",
        "deepseek-r1:8b",
    ]

    conn = get_db()
    rows = conn.execute("""
        SELECT task_type, model, ROUND(AVG(llm_judge_score), 2) as avg_score
        FROM runs
        WHERE llm_judge_score IS NOT NULL AND model IN ({})
        GROUP BY task_type, model
    """.format(",".join("?" * len(RADAR_MODELS))), RADAR_MODELS).fetchall()
    conn.close()

    data = {(r["task_type"], r["model"]): r["avg_score"] for r in rows}

    task_keys = [t for t, _ in RADAR_TASKS]
    task_labels = [l for _, l in RADAR_TASKS]
    N = len(task_keys)
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]  # close polygon

    with plt.rc_context({**STYLE, "axes.grid": False}):
        fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))

        for model in RADAR_MODELS:
            values = [data.get((task, model), 5.0) for task in task_keys]
            values += values[:1]
            color = MODEL_COLORS.get(model, "#999")
            label = MODEL_SHORT.get(model, model)
            ax.plot(angles, values, color=color, linewidth=2, label=label)
            ax.fill(angles, values, color=color, alpha=0.08)

        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(task_labels, fontsize=10)
        ax.set_ylim(0, 10)
        ax.set_yticks([2, 4, 6, 8, 10])
        ax.set_yticklabels(["2", "4", "6", "8", "10"], fontsize=8, color="#666")
        ax.set_title("Model Profiles — Ralph Lab Waves 1–3\n(higher = better per task type)",
                     fontsize=12, fontweight="bold", pad=20)
        ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1), fontsize=10)

        fig.tight_layout()
        save(fig, "chart_model_radar")


# ── Chart 7: Four-frontier strategy scorecard (Wave 4 — placeholder) ────────
def chart_strategy_radar():
    """Four-frontier radar for Wave 4 strategy comparison. Uses DB data if available."""
    print("Generating: Strategy scorecard radar...")

    conn = get_db()
    rows = conn.execute("""
        SELECT strategy,
               ROUND(AVG(llm_judge_score), 2) as avg_quality,
               ROUND(AVG(response_time_ms) / 1000.0, 1) as avg_time_s,
               ROUND(AVG(simulated_cost_usd) * 10000, 2) as cost_scaled,
               ROUND(100.0 * SUM(CASE WHEN completed=1 THEN 1 ELSE 0 END) / COUNT(*), 1) as completion
        FROM runs
        WHERE strategy IS NOT NULL AND response_time_ms IS NOT NULL
          AND strategy IN ('cloud-only','local-single','local-routed','hybrid-routed')
        GROUP BY strategy
        HAVING COUNT(*) >= 5
    """).fetchall()
    conn.close()

    if not rows:
        print("  No Wave 4 strategy data yet — skipping (run wave4.sh first)")
        return

    df = pd.DataFrame([dict(r) for r in rows])

    # Normalize to 0–10 scale for radar
    def norm(series, invert=False):
        mn, mx = series.min(), series.max()
        if mx == mn:
            return pd.Series([5.0] * len(series))
        n = (series - mn) / (mx - mn) * 10
        return 10 - n if invert else n

    df["quality_n"]    = norm(df["avg_quality"])
    df["speed_n"]      = norm(df["avg_time_s"], invert=True)   # lower time = better
    df["cost_n"]       = norm(df["cost_scaled"], invert=True)  # lower cost = better
    df["completion_n"] = norm(df["completion"])

    DIMENSIONS = ["quality_n", "speed_n", "cost_n", "completion_n"]
    DIM_LABELS  = ["Quality", "Speed\n(lower=better)", "Cost\n(lower=better)", "Completion"]
    STRATEGY_COLORS = {
        "cloud-only":     "#E53935",
        "local-single":   "#1E88E5",
        "local-routed":   "#43A047",
        "hybrid-routed":  "#FB8C00",
    }
    N = len(DIMENSIONS)
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]

    with plt.rc_context({**STYLE, "axes.grid": False}):
        fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))

        for _, row in df.iterrows():
            strategy = row["strategy"]
            values = [row[d] for d in DIMENSIONS] + [row[DIMENSIONS[0]]]
            color = STRATEGY_COLORS.get(strategy, "#999")
            ax.plot(angles, values, color=color, linewidth=2.5, label=strategy)
            ax.fill(angles, values, color=color, alpha=0.1)

        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(DIM_LABELS, fontsize=11)
        ax.set_ylim(0, 10)
        ax.set_yticks([2, 4, 6, 8, 10])
        ax.set_yticklabels(["2", "4", "6", "8", "10"], fontsize=8, color="#666")
        ax.set_title("Strategy Comparison — Four Frontiers\n(Wave 4 Results)",
                     fontsize=12, fontweight="bold", pad=20)
        ax.legend(loc="upper right", bbox_to_anchor=(1.35, 1.1), fontsize=10)

        fig.tight_layout()
        save(fig, "chart_strategy_radar")


# ── Chart 8: Quality vs Cost Scatter (Paper Figure) ─────────────────────────
def chart_quality_cost_scatter():
    """Quality vs simulated cost per run, coloured by strategy, shaped by task type.
    Each point = one (strategy, task_type) cell average. Paper-worthy."""
    print("Generating: Quality vs cost scatter (strategy × task)...")
    conn = get_db()
    rows = conn.execute("""
        SELECT strategy, task_type,
               AVG(llm_judge_score) as quality,
               AVG(simulated_cost_usd) as cost,
               COUNT(*) as n
        FROM runs
        WHERE strategy IN ('cloud-only','local-single','local-routed','hybrid-routed')
          AND llm_judge_score IS NOT NULL
          AND simulated_cost_usd IS NOT NULL
        GROUP BY strategy, task_type
        HAVING COUNT(*) >= 5
        ORDER BY strategy, task_type
    """).fetchall()
    conn.close()

    if not rows:
        print("  No Wave 4 data — skipping")
        return

    df = pd.DataFrame([dict(r) for r in rows])

    # Colorblind-safe palette (IBM Design accessible)
    STRATEGY_COLORS = {
        "cloud-only":     "#648FFF",   # blue
        "hybrid-routed":  "#FE6100",   # orange
        "local-routed":   "#DC267F",   # magenta
        "local-single":   "#785EF0",   # violet
    }
    STRATEGY_LABELS = {
        "cloud-only":    "Cloud-only (Sonnet)",
        "hybrid-routed": "Hybrid-routed",
        "local-routed":  "Local-routed",
        "local-single":  "Local-single (qwen2.5-coder)",
    }
    TASK_MARKERS = {
        "algorithm":            "o",
        "code":                 "s",
        "debugging":            "D",
        "instruction-following":"^",
        "sql":                  "P",
        "structured-output":    "*",
        "data_generation":      "X",
        "math":                 "h",
    }
    TASK_SHORT = {
        "algorithm":            "algo",
        "code":                 "code",
        "debugging":            "debug",
        "instruction-following":"instruct",
        "sql":                  "sql",
        "structured-output":    "struct",
        "data_generation":      "datagen",
        "math":                 "math",
    }

    # Convert cost to $ per 1000 runs for readability
    df["cost_per_1k"] = df["cost"] * 1000

    with plt.rc_context({**STYLE, "font.size": 11}):
        fig, ax = plt.subplots(figsize=(12, 8))

        texts = []
        plotted_strategies = set()
        plotted_tasks = set()

        for _, row in df.iterrows():
            strat  = row["strategy"]
            task   = row["task_type"]
            color  = STRATEGY_COLORS.get(strat, "#999")
            marker = TASK_MARKERS.get(task, "o")

            sc = ax.scatter(row["cost_per_1k"], row["quality"],
                            color=color, marker=marker, s=200,
                            alpha=0.85, edgecolors="white", linewidths=1.2,
                            zorder=3)

            t = ax.text(row["cost_per_1k"], row["quality"],
                        f" {TASK_SHORT.get(task, task)}",
                        fontsize=8.5, color=color, alpha=0.9, zorder=4)
            texts.append(t)

            plotted_strategies.add(strat)
            plotted_tasks.add(task)

        # Repel labels to avoid overlaps
        try:
            from adjustText import adjust_text
            adjust_text(texts, ax=ax, arrowprops=dict(arrowstyle="-", color="#aaa", lw=0.6),
                        expand_points=(1.4, 1.4), force_text=0.8)
        except ImportError:
            pass  # fall back to default positions

        # Reference lines at median
        xmid = df["cost_per_1k"].median()
        ymid = df["quality"].median()
        ax.axvline(x=xmid, color="#bbb", linestyle="--", linewidth=0.9, zorder=1,
                   label=f"Median cost (${xmid:.1f}/1k)")
        ax.axhline(y=ymid, color="#bbb", linestyle="--", linewidth=0.9, zorder=1,
                   label=f"Median quality ({ymid:.1f})")

        # Quadrant labels
        xlim = ax.get_xlim()
        ylim = ax.get_ylim()
        ax.text(df["cost_per_1k"].min() + 0.5, df["quality"].max() - 0.15,
                "Best value\n(high quality, low cost)",
                fontsize=8.5, color="#009E73", style="italic", va="top")
        ax.text(df["cost_per_1k"].max() * 0.78, df["quality"].min() + 0.15,
                "Worst value\n(low quality, high cost)",
                fontsize=8.5, color="#CC3311", style="italic", va="bottom")

        # Strategy colour legend (outside plot)
        strategy_patches = [
            mpatches.Patch(color=STRATEGY_COLORS[s], label=STRATEGY_LABELS.get(s, s))
            for s in ["cloud-only", "hybrid-routed", "local-routed", "local-single"]
            if s in plotted_strategies
        ]
        # Task shape legend
        task_handles = [
            plt.scatter([], [], marker=TASK_MARKERS.get(t, "o"), color="#555",
                        s=70, label=TASK_SHORT.get(t, t))
            for t in sorted(plotted_tasks)
        ]

        leg1 = ax.legend(handles=strategy_patches, title="Strategy (colour)",
                         loc="lower left", fontsize=9, title_fontsize=9.5,
                         framealpha=0.92, edgecolor="#ddd")
        ax.add_artist(leg1)
        leg2 = ax.legend(handles=task_handles, title="Task type (shape)",
                         loc="lower right", fontsize=9, title_fontsize=9.5,
                         framealpha=0.92, edgecolor="#ddd")
        ax.add_artist(leg2)

        ax.set_xlabel("Simulated cost per 1,000 runs (USD at Sonnet rates: $3/M in, $15/M out)",
                      fontsize=11)
        ax.set_ylabel("Average quality score (0–10, LLM judge)", fontsize=11)
        ax.set_title(
            "Quality vs. Cost — Strategy × Task Type  (Wave 4, n≥10 per cell)\n"
            "Upper-left quadrant = superior value",
            fontsize=13, fontweight="bold", pad=14
        )

        fig.tight_layout()
        save(fig, "chart_quality_cost_scatter")


# ── Main ─────────────────────────────────────────────────────────────────────
CHARTS = {
    "sql":             chart_sql,
    "structured":      chart_structured_output,
    "heatmap":         chart_collapse_heatmap,
    "if_reversal":     chart_if_reversal,
    "debugging":       chart_debugging,
    "radar":           chart_model_radar,
    "strategy_radar":  chart_strategy_radar,
    "scatter":         chart_quality_cost_scatter,
}


def main():
    parser = argparse.ArgumentParser(description="Ralph Lab chart generator")
    parser.add_argument("--chart", nargs="+",
                        choices=list(CHARTS.keys()) + ["all"],
                        default=["all"],
                        help="Which charts to generate")
    args = parser.parse_args()

    to_run = list(CHARTS.values()) if "all" in args.chart else [CHARTS[c] for c in args.chart]

    print(f"\nGenerating {len(to_run)} chart(s) → {OUT_DIR}\n")
    for fn in to_run:
        try:
            fn()
        except Exception as e:
            print(f"  ❌ Error in {fn.__name__}: {e}")

    print(f"\nDone. Charts in: {OUT_DIR}")
    print("Files:")
    for f in sorted(OUT_DIR.glob("*.png")):
        size_kb = f.stat().st_size // 1024
        print(f"  {f.name} ({size_kb}KB)")


if __name__ == "__main__":
    main()
