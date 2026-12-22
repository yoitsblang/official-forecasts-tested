"""The picture for the operating-room pause: three hospital systems, same scale (Claude, 2026-12-22).   python -m augur.orpause_chart"""
import json
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np

R = Path(__file__).resolve().parents[1]; J = json.loads((R / "research/patterns/orpause_hours.json").read_text()); INK, SOFT, GRID, BLUE, GREY = "#191919", "#666666", "#e6e6e6", "#257de0", "#9a9a9a"
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
fig, ax = plt.subplots(1, 3, figsize=(12.5, 4.4), sharey=True, dpi=150); fig.patch.set_facecolor("white"); x = np.arange(48) / 2 + .25
for a, k, t, s in ((ax[0], "social security (IMSS)", "Social security hospitals", "three gaps a day, down to 18 to 31%"), (ax[1], "health ministry (SSA)", "Health ministry hospitals", "the same gaps, down to 34 to 55%"), (ax[2], "private", "Private hospitals", "no gap at those hours")):
    c, n = (100 * np.array(J[k][v]) / np.mean(J[k][v]) for v in ("caesareans", "natural")); a.set_facecolor("white"); [a.axvline(h, color=SOFT, lw=1, ls=(0, (3, 3))) for h in (7.75, 14.75, 20.75)]; a.plot(x, n, color=GREY, lw=2, solid_capstyle="round"); a.plot(x, c, color=BLUE, lw=2, solid_capstyle="round"); a.set_xlim(0, 24); a.set_ylim(0, 420); a.set_xticks([0, 7.75, 14.75, 20.75], ["midnight", "7:45 am", "2:45 pm", "8:45 pm"]); a.set_yticks([0, 100, 200, 300, 400]); a.tick_params(colors=SOFT, length=0, labelsize=10); a.grid(axis="y", color=GRID, lw=.8); a.set_axisbelow(True); [z.set_visible(False) for z in a.spines.values()]
    a.set_title(t, loc="left", fontsize=12, color=INK, fontweight="bold", pad=22); a.text(0, 1.035, s, transform=a.transAxes, fontsize=10.5, color=SOFT)
for y0, col, w in ((385, BLUE, "Caesareans"), (345, GREY, "Natural births")): ax[0].plot([1, 2.4], [y0, y0], color=col, lw=2, zorder=5); ax[0].text(2.9, y0, w, va="center", fontsize=10, color=INK, zorder=5, bbox=dict(facecolor="white", edgecolor="none", pad=3))
ax[0].set_ylabel("Births per half hour, own 24-hour average = 100", fontsize=10, color=SOFT); fig.text(.05, .015, "Mexico, single births of 2022 to 2025: 1.18 million, 1.74 million and 1.46 million. Open birth register (SINAC). Dashed: middle of the hours fixed beforehand on births of 2021.", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .05, 1, 1), w_pad=2.5)
out = R / "public_repo/findings/img"; out.mkdir(parents=True, exist_ok=True); fig.savefig(out / "operating-room-pause.png", facecolor="white"); print(out)
