"""The picture for the shift finding: three panels, same scale (Claude, 2026-12-22).   python -m augur.birthclock_chart"""
import json
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np

R = Path(__file__).resolve().parents[1]; P = R / "research/patterns"; J = json.loads((P / "step_ten_years.json").read_text()); S = json.loads((P / "scores_not_induced_2016_2025.json").read_text()); INK, SOFT, GRID, BLUE = "#191919", "#666666", "#e6e6e6", "#257de0"
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
fig, ax = plt.subplots(1, 3, figsize=(12.5, 4.3), sharey=True, dpi=150); fig.patch.set_facecolor("white")
for a, v, rate, t, s in ((ax[0], S["score 10"]["half_hours"], S["score 10"]["share"], "Perfect score: 10 out of 10", "jumps 31% at 7 am and 15% at 7 pm"), (ax[1], J["score"]["half_hours"], J["score"]["rate"], "Low score: under 7", "falls 15% at 7 am, no step at 7 pm"), (ax[2], J["machine"]["half_hours"], J["machine"]["rate"], "Breathing machine for over six hours", "falls 4% at 7 am")):
    y = 100 * np.array(v) / rate; x = np.arange(48) / 2 + .25; a.set_facecolor("white"); [a.axvline(h, color=SOFT, lw=1, ls=(0, (3, 3))) for h in (7, 19)]; a.plot(x, y, color=BLUE, lw=2, solid_capstyle="round"); a.set_xlim(0, 24); a.set_ylim(80, 130); a.set_xticks([0, 7, 12, 19], ["midnight", "7 am", "noon", "7 pm"]); a.set_yticks([80, 90, 100, 110, 120, 130]); a.tick_params(colors=SOFT, length=0, labelsize=10); a.grid(axis="y", color=GRID, lw=.8); a.set_axisbelow(True); [z.set_visible(False) for z in a.spines.values()]; a.get_xticklabels()[0].set_ha("left")
    a.set_title(t, loc="left", fontsize=12, color=INK, fontweight="bold", pad=22); a.text(0, 1.035, s, transform=a.transAxes, fontsize=10.5, color=SOFT)
ax[0].set_ylabel("24-hour average = 100", fontsize=10, color=SOFT); fig.text(.05, .015, "15.2 million US hospital births through the birth canal, one baby, not induced, 2016 to 2025. CDC birth certificates. Dashed: usual shift changes.", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .05, 1, 1), w_pad=2.5)
out = R / "public_repo/findings/img"; out.mkdir(parents=True, exist_ok=True); fig.savefig(out / "shift-change.png", facecolor="white"); print(out)
