"""The picture for the finding on star ratings.   python -m augur.starcar_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(outs=("public_repo/findings/img/star-ratings.png",)):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    e, k = json.loads((R / "research/stars/results_exam.json").read_text()), json.loads((R / "research/stars/results_attempts.json").read_text()); INK, SOFT, GRID, BLUE, GREY = "#191919", "#666666", "#e6e6e6", "#257de0", "#8a8f98"
    plt.rcParams.update({"font.family": "Segoe UI", "text.color": INK}); fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 4.9), dpi=150, gridspec_kw=dict(width_ratios=[1, 1.1]))
    n = k["K3 no pickups"]; T = (("Heavier car,\nall pairs", e["S1"]["weight_right"], BLUE), ("Heavier car,\nno pickups", n["weight"], BLUE), ("Better stars,\nno pickups", n["stars"], GREY), ("Better stars,\nall pairs", e["S1"]["stars_right"], GREY))
    for i, (t, v, c) in enumerate(T): a.barh(-i, v * 100, height=.58, color=c); a.text(v * 100 + 1.2, -i, f"{v * 100:.0f}%", va="center", fontsize=12); a.text(-1.5, -i, t, va="center", ha="right", fontsize=11)
    a.axvline(50, color=INK, lw=1.2, ls=(0, (4, 3))); a.text(50.8, .48, "coin flip", fontsize=10, va="bottom"); a.set_xlim(0, 92); a.set_ylim(-3.6, .8); a.set_yticks([]); a.set_xticks([0, 25, 50, 75], ["0%", "25%", "50%", "75%"])
    a.set_title("Whose driver lived, when one of the two died", loc="left", fontsize=13, fontweight="bold", pad=12)
    g = list(e["by_gap"].values()); L = ["0-250", "250-500", "500-1,000", "1,000-2,000", "over 2,000"]; b.bar(range(5), [v[1] * 100 for v in g], width=.62, color=BLUE); [b.text(i, v[1] * 100 + 1.5, f"{v[1] * 100:.0f}%", ha="center", fontsize=12) for i, v in enumerate(g)]
    b.axhline(50, color=INK, lw=1.2, ls=(0, (4, 3))); b.set_ylim(0, 104); b.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"]); b.set_xticks(range(5), L); b.set_xlabel("pounds between the two cars", fontsize=11, color=SOFT, labelpad=8)
    b.set_title("Driver of the heavier car lived", loc="left", fontsize=13, fontweight="bold", pad=12)
    for z, x in ((a, "x"), (b, "y")): z.set_facecolor("white"); z.tick_params(colors=SOFT, length=0, labelsize=10.5, pad=6); z.grid(axis=x, color=GRID, lw=.8); z.set_axisbelow(True); [s.set_visible(False) for s in z.spines.values()]
    fig.text(.02, .012, f"{e['pairs']:,} US crashes of 2020 to 2024 between two rated cars of model year 2011 or newer in which exactly one driver died (FARS, NHTSA ratings).", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .04, 1, 1), w_pad=2.5)
    for p in outs: fig.savefig(R / p, facecolor="white"); print(p)


if __name__ == "__main__": draw()
