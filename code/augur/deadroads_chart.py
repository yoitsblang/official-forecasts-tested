"""The picture and the small tables for finding 20.   python -m augur.deadroads_chart"""
import json
import numpy as np, pandas as pd
from pathlib import Path
from .deadroads import D, OUT

R = Path(__file__).resolve().parents[1]


def summary():
    f = pd.read_parquet(D / "exam_2019.parquet"); f["rk"] = f.ours.rank(ascending=False, method="first"); f["r5"] = f["heat5_0.5"].rank(ascending=False, method="first"); E = [0, 100, 1000, 5000, 10000, 20000]; J = {}
    for k, c in (("ours", "rk"), ("five_year_heat_map", "r5")): g = f.y.groupby(pd.cut(f[c], E)); J[k] = dict(another_percent=[round(float(x) * 100, 1) for x in g.agg(lambda s: (s > 0).mean())], mean=[round(float(x), 2) for x in g.mean()])
    z = f[(f.rk <= 5000) & (f.five == 0)]; o = f[(f.rk > 5000) & (f.five == 1)]; n = f[f["count"] == 0]
    S = dict(ranks=["1-100", "101-1,000", "1,001-5,000", "5,001-10,000", "10,001-20,000"], by_rank=J, any_square_percent=round(float((f.y > 0).mean() * 100), 1), on_our_list_without_one_in_five_years=dict(squares=len(z), next_five=round(float(z.y.mean()), 2)), off_our_list_with_one_in_five_years=dict(squares=len(o), next_five=round(float(o.y.mean()), 2)), said_and_came={str(k): [round(float(f.nlargest(k, "ours").ours.sum())), int(f.nlargest(k, "ours").y.sum())] for k in (1000, 5000, 20000)}); (OUT / "summary.json").write_text(json.dumps(S, indent=1)); return S


def draw(outs=("public_repo/findings/img/deadly-roads.png",)):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    S = summary(); J = json.loads((OUT / "exam_2019.json").read_text()); c = J["caught"]["5000"]; INK, SOFT, GRID, BLUE, GREY = "#191919", "#666666", "#e6e6e6", "#257de0", "#8a8f98"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 4.9), dpi=150, gridspec_kw=dict(width_ratios=[1, 1.1])); T = (("Our forecast", c["ours"], BLUE), ("Heat map, all 19 years", max(c[f"heatall_{w}"] for w in ("0.25", "0.5", "1.0")), GREY), ("Heat map, last five years", J["best_five_year_map"]["5000"], GREY), ("Count, last five years", c["five_count"], GREY))
    for i, (n, v, k) in enumerate(T): a.barh(-i, v, height=.58, color=k); a.text(v + 90, -i, f"{v:,.0f}", va="center", fontsize=11.5, color=INK); a.text(-110, -i, n, va="center", ha="right", fontsize=11, color=INK)
    a.set_xlim(0, 8200); a.set_ylim(-3.6, .6); a.set_yticks([]); a.set_xticks([0, 2000, 4000, 6000], ["0", "2,000", "4,000", "6,000"]); a.set_title("Deadly crashes caught by a list of 5,000 squares", loc="right", fontsize=13, color=INK, fontweight="bold", pad=16)
    x = np.arange(5); o, h = S["by_rank"]["ours"]["another_percent"], S["by_rank"]["five_year_heat_map"]["another_percent"]
    for d, v, k, n in ((-.2, o, BLUE, "Our order"), (.2, h, GREY, "Order of the five-year heat map")):
        b.bar(x + d, v, width=.36, color=k, label=n); [b.text(q + d, z + 1.5, f"{z:.0f}%", ha="center", fontsize=10.5, color=INK) for q, z in zip(x, v)]
    w = S["any_square_percent"]; b.axhline(w, color=INK, lw=1.2, ls=(0, (4, 3))); b.text(4.5, w - 2, f"any square that had one before: {w:.0f}%", ha="right", va="top", fontsize=10, color=INK, bbox=dict(facecolor="white", edgecolor="none", pad=1.5, alpha=.92)); b.set_xticks(x, S["ranks"], fontsize=9.5); b.set_ylim(0, 108); b.set_yticks([0, 50, 100], ["0", "50%", "100%"]); b.set_xlabel("Rank of the square", fontsize=10.5, color=SOFT); b.legend(frameon=False, fontsize=10.5, loc="upper right"); b.set_title("Another deadly crash within five years", loc="left", fontsize=13, color=INK, fontweight="bold", pad=16)
    for z, g in ((a, "x"), (b, "y")): z.set_facecolor("white"); z.tick_params(colors=SOFT, length=0, labelsize=10.5, pad=6); z.grid(axis=g, color=GRID, lw=.8); z.set_axisbelow(True); [s.set_visible(False) for s in z.spines.values()]
    fig.text(.02, .012, "US deadly crashes of 2020 to 2024 (FARS), half-kilometre squares ranked from 2001 to 2019 only.", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .04, 1, 1), w_pad=2.5)
    for p in outs: fig.savefig(R / p, facecolor="white"); print(p)
    print(json.dumps(S))


if __name__ == "__main__": draw()
