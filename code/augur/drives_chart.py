"""Picture for the finding on hard drives (F335).   python -m augur.drives_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(out="public_repo/findings/img/hard-drives.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    J = json.loads((R / "research/drives/year.json").read_text()); INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); K = "187, 197 or 198"
    L = [("All four numbers are zero", J["clean"][2], "#8a8a8a"), None, ("up to 8", J[f"same | {K} | 1 to 8"][2], "#c9b28f"), ("9 to 100", J[f"same | {K} | 9 to 100"][2], "#c9b28f"), ("over 100", J[f"same | {K} | over 100"][2], "#c9b28f"), None, ("up to 8", J[f"grown | {K} | 1 to 8"][2], "#c0392b"), ("9 to 100", J[f"grown | {K} | 9 to 100"][2], "#c0392b"), ("over 100", J[f"grown | {K} | over 100"][2], "#c0392b")]
    fig, ax = plt.subplots(figsize=(8.4, 4.7), dpi=200)
    for i, r in enumerate(L):
        if r: ax.barh(-i, r[1], height=.7, color=r[2]); ax.text(r[1] + .6, -i, f"{r[1]:.1f}%" if r[1] < 10 else f"{r[1]:.0f}%", va="center", fontsize=11.5, color=INK); ax.text(-.6, -i, r[0], ha="right", va="center", fontsize=11, color=INK)
    ax.text(-8.2, -3, "Errors, but\nno new ones", ha="right", va="center", fontsize=11, color="#8a6d3b", fontweight="bold"); ax.text(-8.2, -7, "Errors that\ngrew", ha="right", va="center", fontsize=11, color="#c0392b", fontweight="bold")
    ax.set_xlim(0, 47); ax.set_ylim(-len(L) + .5, .6); ax.set_yticks([]); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]
    fig.suptitle("A growing error count matters more than a high one", x=.03, ha="left", fontsize=15, fontweight="bold", color=INK, y=.975); fig.text(.03, .885, "Hard drives that failed within a year, by error count (SMART 187, 197 or 198) at the start", fontsize=10, color=SOFT); fig.text(.03, .02, "Grew or not: in the three months before. Backblaze data centers, 2024 to September 2026. 3,376 to 1.9 million drives per bar, counted each quarter.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.335, right=.98, top=.86, bottom=.08); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
