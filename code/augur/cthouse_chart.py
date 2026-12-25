"""Picture for the finding "Is my house valued too high?" (F326).   python -m augur.cthouse_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]; F = R / "research/cthouse/tables.json"
SAY = ["below 80%", "80 to 90%", "90 to 95%", "95 to 100%", "100 to 110%", "above 110%"]


def draw(out="public_repo/findings/img/house-value.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    T = json.loads(F.read_text(encoding="utf8")); INK, SOFT, BLUE, PALE = "#191919", "#666666", "#2a78d6", "#a9c8ee"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(8.4, 4.6), dpi=200); allp = dict((c[0], c[2]) for c in T["clues"])["All homes"]
    for i, (_, p, n) in enumerate(T["near"]): ax.bar(i, p, width=.66, color=BLUE if p >= allp else PALE); ax.text(i, p + .5, f"{p}%", ha="center", va="bottom", fontsize=13, fontweight="bold", color=INK); ax.text(i, -.7, SAY[i], ha="center", va="top", fontsize=10.5, color=INK); ax.text(i, -2.2, f"{n:,} homes", ha="center", va="top", fontsize=8.5, color=SOFT)
    ax.plot([-.5, 2.6], [allp, allp], color=INK, lw=1, ls=(0, (4, 3)), zorder=0); ax.text(-.5, allp + .3, f"all homes: {allp}%", ha="left", va="bottom", fontsize=9.5, color=SOFT); ax.set_ylim(-3.4, 22); ax.set_xlim(-.55, 5.55); ax.set_yticks([]); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]; ax.plot([-.5, 5.5], [0, 0], color="#cccccc", lw=.8)
    ax.text(2.5, -4.1, "The town's value as a share of the price you paid, brought up to date", ha="center", va="top", fontsize=10.5, color=INK, clip_on=False)
    fig.suptitle("Is the town's value of a house too high? The price paid tells most.", x=.03, ha="left", fontsize=14.5, fontweight="bold", color=INK, y=.97); fig.text(.03, .86, "Share of homes whose new town value was at least 10% above the price they then sold for", fontsize=10.5, color=SOFT); fig.text(.03, .02, "Connecticut, revaluations of 2022 to 2025, bought in a normal sale within 15 years. Source: data.ct.gov, FHFA house price index.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.03, right=.97, top=.85, bottom=.15); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
