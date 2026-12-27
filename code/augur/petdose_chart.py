"""Picture for the finding on flea tablets (F363).   python -m augur.petdose_chart [file]"""
import json
import sys
from pathlib import Path

import numpy as np

from . import petdose as P

R = Path(__file__).resolve().parents[1] / "research/petdose"


def draw(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, SOFT, RED, BLUE, GREY = "#191919", "#666666", "#c4512d", "#2f6690", "#9aa7b0"
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    e = json.loads((R / "exam.json").read_text(encoding="utf-8"))["times as many, doubled dose"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 6), dpi=180, gridspec_kw=dict(width_ratios=[1.2, 1]))
    x = np.linspace(5, 100, 4000)
    for n, c in (("NexGard", BLUE), ("Simparica Trio", RED)):
        a.plot(x, P.rel(x, [n] * len(x)), color=c, lw=2.2)
    a.set_xlim(5, 100); a.set_ylim(.9, 2.75); a.set_yticks([1, 1.5, 2, 2.5], ["the least\nthe label wants", "1.5 times", "2 times", "2.5 times"], fontsize=10.5, color=INK)
    a.set_xticks([10, 24, 44, 60, 88], ["10", "24", "44", "60", "88 lb"], fontsize=11, color=INK); a.grid(axis="y", color="#e6e6e6"); a.set_axisbelow(True)
    a.text(25.5, 2.56, "NexGard", color=BLUE, fontsize=12.5, fontweight="bold"); a.text(46, 2.05, "Simparica Trio", color=RED, fontsize=12.5, fontweight="bold")
    a.set_title("Dose per pound, by the weight of the dog.\nIt jumps each time the dog crosses a line", loc="left", fontsize=12, color=INK, pad=10)
    rows = [("Stomach (vomiting,\ndiarrhea)", "gut", RED), ("Tremor, staggering\nwithout a seizure", "nerve without seizure", RED), ("Seizures", "seizure", GREY), ("Tablet did not work", "fail", GREY)]
    b.axvline(0, color=INK, lw=1)
    for i, (n, k, c) in enumerate(rows):
        m, lo, hi = (100 * (v - 1) for v in e[k])
        b.plot([lo, hi], [-i, -i], color=c, lw=5, alpha=.45, solid_capstyle="round"); b.plot(m, -i, "o", color=c, ms=11)
        b.text(m, -i + .23, f"{m:+.0f}%", ha="center", fontsize=13.5, fontweight="bold", color=INK); b.text(-22, -i, n, ha="right", va="center", fontsize=11.5, color=INK)
    b.set_xlim(-21, 40); b.set_ylim(-3.6, .6); b.set_yticks([]); b.set_xticks([-20, 0, 20, 40], ["-20%", "same", "+20%", "+40%"], fontsize=10.5, color=INK)
    b.set_title("Twice the dose per pound:\nhow many more reports to the FDA", loc="left", fontsize=12, color=INK, pad=10)
    for q in (a, b):
        q.tick_params(length=0); [q.spines[s].set_visible(False) for s in ("top", "right", "left")]
    fig.suptitle("Dogs just over a weight line: owners report more upset stomachs, but not more seizures", x=.03, ha="left", fontsize=16, fontweight="bold", color=INK, y=.975)
    fig.text(.03, .02, "66,632 reports on six brands, January 2023 to 2026; bars show the 95% range. Reports are not proof, and nobody knows how many dogs took a tablet without a report. Source: openFDA; US labels.", fontsize=8.5, color=SOFT)
    fig.subplots_adjust(left=.105, right=.985, top=.79, bottom=.12, wspace=.42)
    fig.savefig(out)


if __name__ == "__main__":
    draw(sys.argv[1] if len(sys.argv) > 1 else "public_repo/findings/img/flea-tablets.png")
