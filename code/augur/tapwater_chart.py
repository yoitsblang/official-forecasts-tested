"""The picture for finding 21: whose list held the systems that broke a limit, and what happens after a formal order.   python -m augur.tapwater_chart"""
import json
import numpy as np
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(outs=("public_repo/findings/img/tap-water.png",)):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    J = json.loads((R / "research/tapwater/exam.json").read_text()); INK, SOFT, GRID, BLUE, GREY, AMBER = "#191919", "#666666", "#e6e6e6", "#257de0", "#8a8f98", "#b45f06"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 4.9), dpi=150, gridspec_kw=dict(width_ratios=[1, 1.05])); t = J["together"]; T = (("Our forecast", t["ours"], BLUE), ("One rule: most limits\nbroken in the last year", t["year1"], BLUE), ("EPA's priority list", t["epa"], GREY)); m = max(q[1] for q in T)
    for i, (n, v, k) in enumerate(T): a.barh(-i, v, height=.58, color=k, alpha=.6 if i == 1 else 1); a.text(v + m * .015, -i, f"{v:,.0f}", va="center", fontsize=11.5, color=INK); a.text(-m * .02, -i, n, va="center", ha="right", fontsize=11, color=INK)
    a.set_xlim(0, m * 1.15); a.set_ylim(-2.6, .6); a.set_yticks([]); a.set_xticks(np.arange(0, m, 1000), [f"{int(x):,}" for x in np.arange(0, m, 1000)]); a.set_title("Systems that broke a limit within a year, found\nby lists of equal length, 2021 to 2026", loc="left", fontsize=13, color=INK, fontweight="bold", pad=14)
    for g, n, c in (("arsenic", "Arsenic", AMBER), ("None", "Any limit", GREY)):
        y = J["orders"][g]["years"]; x = [q[0] for q in y]; z = [q[2] * 100 for q in y]; b.plot(x, z, color=c, lw=2.2, marker="o", ms=6, mec="white", mew=1.2); b.annotate(n, (x[-1], z[-1]), xytext=(8, 0), textcoords="offset points", va="center", fontsize=10.5, color=INK); [b.annotate(f"{z[i]:.0f}%", (x[i], z[i]), xytext=((0, 9) if i == 0 else (14, 8)), textcoords="offset points", ha="center", fontsize=10.5, color=INK) for i in (0, 4)]
    k = max(len(J["orders"][g]["years"]) for g in ("arsenic", "None")); b.set_xlim(.6, k + 1.5); b.set_ylim(0, 80); b.set_yticks([0, 25, 50, 75], ["0", "25%", "50%", "75%"]); b.set_xticks(range(1, k + 1)); b.set_xlabel("Year after the formal order", fontsize=10.5, color=SOFT); b.set_title("Breaking the same limit again after a system's\nfirst formal order, orders of 2016 to 2020", loc="left", fontsize=13, color=INK, fontweight="bold", pad=14)
    for z, g in ((a, "x"), (b, "y")): z.set_facecolor("white"); z.tick_params(colors=SOFT, length=0, labelsize=10.5, pad=6); z.grid(axis=g, color=GRID, lw=.8); z.set_axisbelow(True); [s.set_visible(False) for s in z.spines.values()]
    fig.text(.02, .012, "US community water systems, EPA records. EPA's own lists of November 2021, January 2023, June 2024 and June 2025.", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .04, 1, 1), w_pad=2.5)
    for p in outs: fig.savefig(R / p, facecolor="white"); print(p)


if __name__ == "__main__": draw()
