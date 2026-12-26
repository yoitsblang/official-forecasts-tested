"""Picture for the finding on nearby airports (F342).   python -m augur.airfare_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(out="public_repo/findings/img/nearby-airport.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    A = json.loads((R / "research/airfare/exam.json").read_text())["all"]["area"]; INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    A = sorted(((k.split(",")[0], v) for k, v in A.items()), key=lambda t: -t[1]["still"]); fig, a = plt.subplots(figsize=(10.6, 5.6), dpi=200); a.text(107, 1.05, "Saved when it is not\nthe busiest airport", ha="left", va="center", fontsize=9.5, color=SOFT)
    for i, (k, v) in enumerate(A): s = 100 * v["still"]; last = i == len(A) - 1; a.barh(-i, s, height=.66, color="#c0392b" if last else "#2f6f8f"); a.text(s - 1.2, -i, f"{s:.0f}%", ha="right", va="center", fontsize=11.5, fontweight="bold", color="white"); a.text(-1.2, -i, k, ha="right", va="center", fontsize=11, color=INK); a.text(107, -i, f"${v['saves_when_other']:.0f}", va="center", fontsize=11.5, color=INK)
    a.set_xlim(0, 128); a.set_ylim(-len(A) + .5, 1.6); a.set_xticks([]); a.set_yticks([]); [s.set_visible(False) for s in a.spines.values()]
    fig.suptitle("How often last year's cheapest airport is the cheapest again", x=.03, ha="left", fontsize=14.5, fontweight="bold", color=INK, y=.975); fig.text(.03, .885, "Same area, same destination, same quarter a year later. Savings per person and direction.", fontsize=10.5, color=SOFT)
    fig.text(.03, .025, "US average fares paid, 7,938 choices, January 2023 to June 2026. Bags not included.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.17, right=.985, top=.87, bottom=.07); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
