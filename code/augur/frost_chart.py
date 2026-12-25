"""The picture for the finding on frost dates.   python -m augur.frost_chart"""
import json
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[1]
SHOW = ["USW00094846", "USW00014922", "USW00003017", "USW00014739", "USW00013739", "USW00094847", "USW00003947", "USW00013874", "USW00024233"]


def draw(outs=("public_repo/findings/img/frost-dates.png",)):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt, pandas as pd
    from augur import frost as f
    e = json.loads((R / "research/frost/results_exam.json").read_text()); INK, SOFT, GRID, BLUE, GREEN, GREY = "#191919", "#666666", "#e6e6e6", "#257de0", "#0f7a55", "#8a8f98"
    plt.rcParams.update({"font.family": "Segoe UI", "text.color": INK}); fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 5.2), dpi=146, gridspec_kw=dict(width_ratios=[1, 1.25])); q = [10, 20, 30, 40, 50, 60, 70, 80, 90]
    a.plot([0, 100], [0, 100], color=INK, lw=1.2, ls=(0, (4, 3)))
    for n, c, t, x, y in (("spring", GREEN, "Spring: right", 63, 79), ("fall", BLUE, "Fall: too early", 63, 32)): v = [e[n]["share"][str(k)] for k in q]; a.plot(q, v, color=c, lw=2, marker="o", ms=8, mec="white", mew=1.5); a.text(x, y, t, fontsize=12, fontweight="bold", ha="left" if n == "fall" else "right")
    a.annotate("said 50%, came 30%", (50, e["fall"]["share"]["50"]), (56, 17), fontsize=11, color=INK, arrowprops=dict(arrowstyle="-", color=SOFT, lw=1)); a.set_xlim(0, 100); a.set_ylim(0, 100); T = [0, 25, 50, 75, 100]; a.set_xticks(T, [f"{t}%" for t in T]); a.set_yticks(T, [f"{t}%" for t in T]); a.set_xlabel("chance of a freeze the official table gives", fontsize=10.5, color=SOFT); a.set_title("How often the freeze really came, 2021 to 2026", loc="left", fontsize=13, fontweight="bold", pad=12)
    T9 = f.table("tab91"); o = pd.read_parquet(f.D / "out_tab91_2021_2026.parquet")
    for i, s in enumerate(SHOW):
        d = o[(o.st == s) & o.F.between(1, 365)].F.to_numpy() - T9.F50[s]; b.scatter(d, np.full(len(d), -i), s=64, color=BLUE, alpha=.75, edgecolor="white", linewidth=1.2, zorder=3); b.text(-31, -i, f"{f.CITY[s].replace(' airport', '')}, {f.day(T9.F50[s])}", va="center", ha="right", fontsize=11)
    b.axvline(0, color=INK, lw=1.2, ls=(0, (4, 3))); b.set_xlim(-30, 34); b.set_ylim(-len(SHOW) + .4, .7); b.set_yticks([]); X = [-20, -10, 0, 10, 20, 30]; b.set_xticks(X, ["20 days early", "10", "official day", "10", "20", "30 days late"]); b.set_title("First freeze of each fall against the official 50% day", loc="left", fontsize=13, fontweight="bold", pad=12)
    for z in (a, b): z.set_facecolor("white"); z.tick_params(colors=SOFT, length=0, labelsize=10.5, pad=6); z.grid(axis="both" if z is a else "x", color=GRID, lw=.8); z.set_axisbelow(True); [s.set_visible(False) for s in z.spines.values()]
    fig.text(.02, .012, f"Left: {e['fall']['stations']:,} places in fall, {e['spring']['stations']:,} in spring (lower 48 states, 32 F). Right: every complete fall since 2021. NOAA Climate Normals 1991-2020 and GHCN-Daily.", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .035, 1, 1), w_pad=1.5)
    for p in outs: fig.savefig(R / p, facecolor="white"); print(p)


if __name__ == "__main__": draw()
