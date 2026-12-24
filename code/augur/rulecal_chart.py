"""The picture for the federal-rules finding: promises kept with extra months allowed, and the sign to look at.   python -m augur.rulecal_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(outs=("public_repo/findings/img/federal-rules.png",)):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    J = json.loads((R / "research/lateness/exam.json").read_text()); INK, SOFT, GRID, BLUE, GREY = "#191919", "#666666", "#e6e6e6", "#257de0", "#8a8f98"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 4.9), dpi=150)
    K = J["kept_after_extra_months"]; A = [("On time", K["0"][0]), ("3 months\nlate", K["3"][0]), ("6 months\nlate", K["6"][0]), ("1 year\nlate", K["12"][0]), ("2 years\nlate", K["24"][0])]
    S = J["slips"]; B = [("Never", S["0"][1]), ("Once", S["1"][1]), ("Twice", S["2"][1]), ("3 or 4\ntimes", S["3-4"][1]), ("5 times\nor more", S["5+"][1])]
    for ax, Q, k, t, l in ((a, A, GREY, "Rules printed by the promised month,\nor no more than this much later", ""), (b, B, BLUE, "Rules printed within a year,\nby how often the date had moved before", "")):
        for i, (n, v) in enumerate(Q): ax.bar(i, v * 100, width=.62, color=k); ax.text(i, v * 100 + 1.2, f"{v:.0%}", ha="center", fontsize=11.5, color=INK)
        ax.set_xticks(range(len(Q)), [q[0] for q in Q]); ax.set_ylim(0, 62); ax.set_yticks([0, 20, 40, 60], ["0", "20%", "40%", "60%"]); ax.set_title(t, loc="left", fontsize=13, color=INK, fontweight="bold", pad=14); ax.set_facecolor("white"); ax.tick_params(colors=SOFT, length=0, labelsize=10.5, pad=6); ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True); [s.set_visible(False) for s in ax.spines.values()]
    fig.text(.02, .012, "US federal rules with a dated next step, calendars of fall 2016 to September 2025, checked against the Federal Register to December 23, 2026.", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .04, 1, 1), w_pad=2.5)
    for p in outs: fig.savefig(R / p, facecolor="white"); print(p)


if __name__ == "__main__": draw()
