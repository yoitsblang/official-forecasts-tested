"""Picture for the finding on heat complaints (F359).   python -m augur.heatday_chart [file]"""
import sys

import pandas as pd

from . import heatday as H


def draw(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, SOFT, RED, BLUE, GREY = "#191919", "#666666", "#c4512d", "#2f6690", "#8a8a8a"
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    x = H.load("exam")
    B, L = [-20, 35, 45, 55, 65, 120], ["under\n35°", "35 to\n44°", "45 to\n54°", "55 to\n64°", "65° and\nup"]
    x["F"] = pd.cut(x.fa, B, right=False, labels=L)
    heat = 100 * x[x.code == "NO HEAT"].groupby("F", observed=True).viol.mean()
    water = 100 * x[x.code == "NO HOT WATER"].groupby("F", observed=True).viol.mean()
    v = x[(x.code == "NO HEAT") & x.visit & x.day & x.tv.between(20, 75)]
    g = 100 * v.groupby((v.tv // 3 * 3 + 1)).agg(v=("viol", "mean"), n=("notreq", "mean"))
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 6), dpi=180)
    a.bar(range(5), heat.values, color=[BLUE, BLUE, "#7d93a3", RED, RED], width=.66)
    for i, z in enumerate(heat.values):
        a.text(i, z + .2, f"{z:.1f}%", ha="center", fontsize=12.5, fontweight="bold", color=INK)
    a.set_xticks(range(5), L, fontsize=11, color=INK)
    a.set_yticks([])
    a.set_ylim(0, 11)
    a.set_title("No-heat complaints that end in a violation, by the\nforecast for the next days when the tenant complained", loc="left", fontsize=12, color=INK, pad=10)
    b.plot(g.index, g.n, color=RED, lw=2.6)
    b.plot(g.index, g.v, color=BLUE, lw=2.6)
    b.axvline(55, color=GREY, lw=1, ls=(0, (4, 3)))
    b.text(54.3, 87, "legal line: 55°", ha="right", fontsize=10.5, color=SOFT)
    b.text(74, 62, "closed: heat\nwas not required", ha="right", va="top", fontsize=11.5, fontweight="bold", color=RED)
    b.text(22, 47, "violation written", fontsize=11.5, fontweight="bold", color=BLUE)
    b.set_ylim(0, 92)
    b.set_xlim(20, 75)
    b.set_yticks([0, 25, 50, 75], ["0", "25", "50", "75%"])
    b.set_xticks([20, 30, 40, 50, 60, 70], [f"{k}°" for k in (20, 30, 40, 50, 60, 70)])
    b.grid(axis="y", color="#e6e6e6", lw=.8)
    b.set_axisbelow(True)
    b.set_xlabel("Temperature outside when the visit was closed (Fahrenheit)", fontsize=11, color=SOFT)
    b.set_title("When an inspector did come by day:\nhow the visit ended", loc="left", fontsize=12, color=INK, pad=10)
    for q in (a, b):
        q.tick_params(length=0, labelsize=10.5, colors=SOFT)
        [q.spines[s].set_visible(False) for s in ("top", "right", "left")]
    fig.suptitle("No heat in New York: warm days ahead halve the chance of a violation", x=.03, ha="left", fontsize=16, fontweight="bold", color=INK, y=.975)
    fig.text(.03, .02, "214,000 complaints, October to May of 2024-25 and 2025-26. Forecast: US weather service, Central Park, mean by day, 24 to 66 hours ahead. Source: New York City open data.", fontsize=8.5, color=SOFT)
    fig.subplots_adjust(left=.03, right=.985, top=.79, bottom=.16, wspace=.12)
    fig.savefig(out)
    print(heat.round(2).tolist(), water.round(2).tolist())


if __name__ == "__main__":
    draw(sys.argv[1] if len(sys.argv) > 1 else "public_repo/findings/img/heat-complaints.png")
