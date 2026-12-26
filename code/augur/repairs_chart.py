"""Picture for the finding on repairs in New York (F341).   python -m augur.repairs_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(out="public_repo/findings/img/repairs.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    H = json.loads((R / "research/repairs/exam.json").read_text())["heat"]["all"]; INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); P = H["by_past"]; T = {"none": "no report in the year before", "1 to 3": "1 to 3 reports", "4 to 30": "4 to 30 reports", "more than 30": "more than 30 reports"}
    fig, a = plt.subplots(figsize=(10.6, 4.4), dpi=200)
    for i, (k, t) in enumerate(T.items()): n, _, v = P[k]; v *= 100; a.barh(-i, v, height=.66, color="#c0392b" if i == 3 else "#2f6f8f"); a.text(v + 1, -i, f"{v:.0f}%", va="center", fontsize=13, fontweight="bold", color=INK); a.text(-1.2, -i, t, ha="right", va="center", fontsize=11, color=INK); a.text(1.2, -i, f"{100 * n / H['n']:.0f}% of these cases", va="center", fontsize=9, color="white")
    a.set_xlim(0, 103); a.set_xticks([]); a.set_yticks([]); [s.set_visible(False) for s in a.spines.values()]
    fig.suptitle('"The heat is back." How often the building is reported again within 30 days', x=.03, ha="left", fontsize=14.5, fontweight="bold", color=INK, y=.975); fig.text(.03, .85, "By the number of heat and hot water reports from the same building in the year before", fontsize=10.5, color=SOFT)
    fig.text(.03, .025, "New York City, 136,011 building-wide heat and hot water cases closed because a tenant said it was fixed, January 2024 to September 2026.", fontsize=8.5, color=SOFT); fig.subplots_adjust(left=.27, right=.985, top=.82, bottom=.09); fig.savefig(R / out); print(out)


if __name__ == "__main__": draw()
