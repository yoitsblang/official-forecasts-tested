"""The picture for the power-plant finding and its tables: gigawatts promised, forecast and built; share that makes it by stage.   python -m augur.plantdates_chart"""
import json, sys
import numpy as np, pandas as pd
from pathlib import Path
from . import plantdates as P

R = Path(__file__).resolve().parents[1]
STAGE = {1: "Planned", 2: "Waiting for\npermits", 3: "Approved", 4: "Building", 5: "More than\nhalf built", 6: "Testing"}


def tables() -> dict:
    f = pd.read_parquet(P.D / "ready2.parquet"); T = int(f.t.max()); z = pd.read_parquet(P.D / "exam.parquet").merge(f, on=["key", "t"]); J = {}
    for h in (12, 24, 36): J[f"gw{h}"] = [dict(list=P.YM(t), promised=round(g.mw.sum() / 1e3, 1), ours=round((g.mw * g[f"p{h}"]).sum() / 1e3, 1), table=round((g.mw * g[f"stat{h}"]).sum() / 1e3, 1), came=round((g.mw * g[f"y{h}"]).sum() / 1e3, 1), gas=[round(float((w := g[g.b == "gas"]).mw.sum() / 1e3), 1), round((w.mw * w[f"p{h}"]).sum() / 1e3, 1), round((w.mw * w[f"y{h}"]).sum() / 1e3, 1)]) for t, g in z[(z.togo <= h) & (z.t + h <= T) & (z.t % 12 == 11)].groupby("t")]
    a = z[(z.togo <= 12) & (z.t + 12 <= T)]; J["stage"] = {STAGE[int(s)].replace("\n", " "): [int(len(g)), round(g.y12.mean(), 3)] + [round(float(q.y12.mean()), 3) if len(q := g[g.togo.between(*w)]) >= 80 else None for w in ((1, 3), (4, 6), (7, 12))] for s, g in a[a.st >= 1].groupby("st")}
    b = a[a.togo >= 1]; J["ontime"] = dict(n=len(b), **{f"m{k}": round(float((b["T"] <= b.togo + k).mean()), 3) for k in (0, 3, 6)}, mw0=round(float(np.average(b["T"] <= b.togo, weights=b.mw)), 3)); first = b.sort_values("t").drop_duplicates("key"); J["ontime_first"] = dict(n=len(first), m0=round(float((first["T"] <= first.togo).mean()), 3), y12=round(float(first.y12.mean()), 3)); J["ontime_year"] = {int(y): round(float((g["T"] <= g.togo).mean()), 3) for y, g in b.groupby(b.t // 12)}
    c = b[(b["T"] <= 36) | (b.t + 36 <= T)]; g = f[(f.b == "gas") & (f.t % 12 == 11)]; J["gas"] = [[int(t // 12), round(q.mw.sum() / 1e3, 1), round(q.mw[q.st <= 3].sum() / 1e3, 1), round((q.mw * q.y36).sum() / 1e3, 1) if t + 36 <= T else None, round(float((q.mw * (q["T"] <= 60)).sum() / 1e3), 1) if t + 60 <= T else None] for t, q in g.groupby("t")]
    (P.HERE / "tables.json").write_text(json.dumps(J, indent=1), encoding="utf8"); return J


def draw(outs=("public_repo/findings/img/power-plants.png",)):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    J = json.loads((P.HERE / "tables.json").read_text()); INK, SOFT, GRID, C = "#191919", "#666666", "#e6e6e6", ("#8a8f98", "#257de0", "#0f7a55"); plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 5.1), dpi=150, gridspec_kw=dict(width_ratios=[1.25, 1])); Q = J["gw24"]
    for j, (k, n) in enumerate((("promised", "Promised by developers"), ("ours", "Our forecast"), ("came", "Really running"))):
        for i, q in enumerate(Q): a.bar(i + (j - 1) * .28, q[k], width=.26, color=C[j], label=n if i == 0 else None); a.text(i + (j - 1) * .28, q[k] + 1.5, f"{q[k]:.0f}", ha="center", fontsize=10, color=INK)
    a.set_xticks(range(len(Q)), ["End of\n" + q["list"][:4] for q in Q]); a.set_ylim(0, 140); a.set_yticks([0, 40, 80, 120]); a.set_title("Gigawatts due within two years of the list", loc="left", fontsize=13, color=INK, fontweight="bold", pad=14); a.legend(frameon=False, loc="upper left", ncol=3, fontsize=10, labelcolor=INK, handlelength=1, columnspacing=1.2, borderaxespad=0)
    for i, (n, v) in enumerate(J["stage"].items()): b.bar(i, v[1] * 100, width=.62, color=C[1]); b.text(i, v[1] * 100 + 2, f"{v[1]:.0%}", ha="center", fontsize=11.5, color=INK)
    b.set_xticks(range(6), STAGE.values()); b.set_ylim(0, 100); b.set_yticks([0, 25, 50, 75, 100], ["0", "25%", "50%", "75%", "100%"]); b.set_title("Due within a year: share that made it,\\nby stage on the list".replace("\\n", "\n"), loc="left", fontsize=13, color=INK, fontweight="bold", pad=14)
    for ax in (a, b): ax.set_facecolor("white"); ax.tick_params(colors=SOFT, length=0, labelsize=10, pad=6); ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True); [s.set_visible(False) for s in ax.spines.values()]
    fig.text(.02, .012, "US generators of 1 megawatt or more on the government's planned list (EIA-860M). Left: December lists. Right: 24 quarterly lists, December 2019 to September 2025.", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .04, 1, 1), w_pad=2.5)
    for p in outs: fig.savefig(R / p if not Path(p).is_absolute() else p, facecolor="white"); print(p)


if __name__ == "__main__": J = tables(); print(json.dumps(J)); draw(*([(sys.argv[1],)] if len(sys.argv) > 1 else []))
