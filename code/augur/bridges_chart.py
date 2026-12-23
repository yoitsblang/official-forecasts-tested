"""The picture for finding 19: how many of the bridges that closed were on the list.   python -m augur.bridges_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def draw(outs=("public_repo/findings/img/bridge-closings.png",)):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    J = json.loads((R / "research/bridges/summary.json").read_text()); INK, SOFT, GRID, BLUE, GREY = "#191919", "#666666", "#e6e6e6", "#257de0", "#8a8f98"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 5), dpi=150, gridspec_kw=dict(width_ratios=[1.15, 1])); f = J["found_first_5000"]; g = J["found_as_long_as_poor"]; y = 0
    for t, rows in (("A list of 5,000 bridges a year", (("Our forecast", f["ours"], BLUE), ("Official condition rating", f["rating"], GREY))), ("A list as long as the \"poor\" label (41,000)", (("Our forecast", g["ours"], BLUE), ("Labelled poor", g["poor"], GREY)))):
        a.text(0, -y + .62, t, fontsize=11.5, color=INK, fontweight="bold")
        for n, v, c in rows: a.barh(-y, v, height=.62, color=c); a.text(v + 60, -y, f"{v:,}", va="center", fontsize=11.5, color=INK); a.text(-80, -y, n, va="center", ha="right", fontsize=11, color=INK); y += 1
        y += 1.1
    a.axvline(J["closed"], color=INK, lw=1.2); a.text(J["closed"] - 60, -y + 1.35, f"all {J['closed']:,} that closed", ha="right", fontsize=10, color=SOFT); a.set_xlim(0, 6100); a.set_ylim(-y + 1.0, 1.1); a.set_yticks([]); a.set_xticks([0, 2000, 4000], ["0", "2,000", "4,000"]); a.set_title("Closings found, 2020 to 2025", loc="left", fontsize=13, color=INK, fontweight="bold", pad=16)
    S = list(J["signs_per_1000"].items())
    for i, (n, v) in enumerate(S): b.barh(-i, v, height=.62, color=BLUE if i else INK); b.text(v + .8, -i, f"{v:g}", va="center", fontsize=11, color=INK); b.text(-1, -i, n[0].upper() + n[1:], va="center", ha="right", fontsize=10.5, color=INK)
    b.set_xlim(0, 55); b.set_ylim(-len(S) + .4, .7); b.set_yticks([]); b.set_xticks([0, 20, 40]); b.set_title("Closed within a year, per 1,000 bridges", loc="left", fontsize=13, color=INK, fontweight="bold", pad=16)
    for z in (a, b): z.set_facecolor("white"); z.tick_params(colors=SOFT, length=0, labelsize=10.5, pad=6); z.grid(axis="x", color=GRID, lw=.8); z.set_axisbelow(True); [s.set_visible(False) for s in z.spines.values()]
    fig.text(.02, .012, "US highway bridges, National Bridge Inventory (BridgeSpan copy). The forecast learned from closings up to 2019 only.", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .05, 1, 1), w_pad=2.5)
    for o in outs: fig.savefig(R / o, facecolor="white"); print(o)


if __name__ == "__main__": draw()
