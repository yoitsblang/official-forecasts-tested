"""Picture for the finding on revaluations (F368).   python -m augur.reval27_chart groups | draw [file]"""
import json
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[1] / "research/reval27"


def groups():
    """Stamford 2022, forecast with weights from the other practice towns: type and neighborhood, 60 homes or more; and the sealed forecast for 2027 by type"""
    import pandas as pd
    from . import reval27 as V
    h, _ = V.frame((2022, 2023)); T = V.towns(); c = [k for k, (n, _) in T.items() if n.upper() == "STAMFORD"][0]; i = h.code == c; x = h[i].copy(); x["p"] = V.pred(x, "both", V.fit(h[~i], "both")); pc = lambda z: round(100 * (float(np.exp(z)) - 1), 1)
    g = [dict(type=k[0], n=len(z), told=pc(z.p.median()), was=pc(z.r.median())) for k, z in x.groupby(["type", "hood"]) if len(z) >= 60]; t = {k: dict(n=len(z), told=pc(z.p.median()), was=pc(z.r.median())) for k, z in x.groupby("type")}
    a = pd.read_csv("ledger/reval27/homes_2027.csv", dtype=dict(hood=str)); a = a[a.code == c]; f = {k: dict(n=len(z), told=pc(z.p.median())) for k, z in a.groupby("type")}; o = dict(groups=g, types_2022=t, types_2027=f, right_side=sum(q["told"] * q["was"] > 0 for q in g), of=len(g)); (R / "stamford.json").write_text(json.dumps(o, indent=1)); return o


def draw(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, SOFT, RED, BLUE, PALE = "#191919", "#666666", "#c4512d", "#2f6690", "#c9d1d6"
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    e, s = (json.loads((R / f"{n}.json").read_text(encoding="utf-8")) for n in ("exam", "stamford")); F = e["both"]["fifths"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.4, 6), dpi=180, gridspec_kw=dict(width_ratios=[1.15, 1]))
    for i, k in enumerate(("least", "middle", "most")):
        for j, (q, c, n) in enumerate((("up5", RED, "share rose 5% or more"), ("down5", BLUE, "share fell 5% or more"))):
            v = F[k][q]; x = i + (j - .5) * .4; a.bar(x, v, width=.37, color=c, label=n if i == 0 else None); a.text(x, v + .8, f"{v:.0f}%", ha="center", fontsize=14, fontweight="bold", color=INK)
    a.set_xticks(range(3), ["fifth we named\nas least likely\nto pay more", "middle fifth", "fifth we named\nas most likely\nto pay more"], fontsize=11, color=INK); a.set_ylim(0, 48); a.set_yticks([]); a.legend(frameon=False, fontsize=10.5, loc="upper center", ncol=2)
    a.set_title("46 towns, forecast from the sales of the year before:\nhow many homes carried more or less of the bill", loc="left", fontsize=12, color=INK, pad=10)
    for k, c, n in (("single", PALE, "single-family"), ("condo", BLUE, "condos"), ("multi", RED, "two to four families")):
        z = [q for q in s["groups"] if q["type"] == k]
        if z: b.scatter([q["told"] for q in z], [q["was"] for q in z], s=[18 + q["n"] / 6 for q in z], color=c, edgecolor=INK, lw=.5, label=n, zorder=3)
    b.axhline(0, color=SOFT, lw=.8); b.axvline(0, color=SOFT, lw=.8); b.set_xlabel("our forecast, %", fontsize=11, color=INK); b.set_ylabel("what happened, %", fontsize=11, color=INK); b.legend(frameon=False, fontsize=10, loc="upper left"); b.tick_params(labelsize=10, colors=INK)
    b.set_title("Stamford 2022: change of a neighborhood\'s share\nagainst the city's middle home", loc="left", fontsize=12, color=INK, pad=10)
    for q in (a, b): [q.spines[w].set_visible(False) for w in ("top", "right", "left")]
    a.tick_params(length=0)
    fig.suptitle("Who pays more after the next revaluation? Last year's sales already say something", x=.03, ha="left", fontsize=16, fontweight="bold", color=INK, y=.975)
    fig.text(.03, .02, f"252,616 Connecticut homes, revaluations of 2024 and 2025. Right: {s['of']} groups of type and neighborhood, bigger dots are more homes; Stamford's own result was not used. Source: State of Connecticut open data.", fontsize=8.5, color=SOFT)
    fig.subplots_adjust(left=.03, right=.985, top=.79, bottom=.19, wspace=.16); fig.savefig(out)


if __name__ == "__main__":
    if sys.argv[1:2] == ["groups"]: o = groups(); print(o["types_2022"], o["types_2027"], o["right_side"], o["of"])
    else: draw(sys.argv[2] if len(sys.argv) > 2 else "public_repo/findings/img/revaluation.png")
