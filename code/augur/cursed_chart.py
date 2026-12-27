"""Picture for the finding on cursed restaurant locations (F344).   python -m augur.cursed_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(out="public_repo/findings/img/cursed-locations.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    X = json.loads((R / "research/cursed/exam.json").read_text()); INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    G = [("no place before", "No food place before"), ("last one 5 years or more", "Lasted five years or more"), ("last one 3 to 5 years", "Lasted three to five years"), ("one short", "Gone within three years"), ("two short", "Two in a row gone that fast"), ("three or more short", "Three or more in a row")]; P = [("2014 to 2016", "#2f6f8f"), ("2021 to 2023", "#e08e45")]
    fig, a = plt.subplots(figsize=(10.6, 6), dpi=190)
    for i, (k, n) in enumerate(G):
        a.text(-1.2, -i, n, ha="right", va="center", fontsize=11.5, color=INK)
        for j, (p, c) in enumerate(P): v = 100 * X[p]["food"]["groups"][k]["gone"]; y = -i + .19 - .38 * j; a.barh(y, v, height=.35, color=c); a.text(v + .8, y, f"{v:.0f}%", va="center", fontsize=11, fontweight="bold", color=INK)
    a.set_xlim(0, 72); a.set_ylim(-len(G) + .4, .6); a.set_xticks([]); a.set_yticks([]); [s.set_visible(False) for s in a.spines.values()]
    for j, (p, c) in enumerate(P): fig.text(.03 + .17 * j, .845, "■", color=c, fontsize=14); fig.text(.053 + .17 * j, .848, "Opened " + p, color=INK, fontsize=10.5)
    fig.suptitle("New food places in Chicago that were gone within three years", x=.03, ha="left", fontsize=14.5, fontweight="bold", color=INK, y=.975); fig.text(.03, .9, "By how long the last food place at the same address had lasted.", fontsize=10.5, color=SOFT)
    fig.text(.03, .025, "City of Chicago business licenses, 5,106 openings. Gone means the license was no longer valid. Food halls and sales under the same name left out.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.27, right=.985, top=.83, bottom=.07); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
