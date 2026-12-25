"""The two pictures for the aftershock finding: the archive and the complete record; what the method says and what comes, by depth.   python -m augur.oafdeep_chart"""
import json, sys
import numpy as np, pandas as pd
from pathlib import Path
from .oafdeep import ratio, OUT

R = Path(__file__).resolve().parents[1]
BANDS = [(0, 35), (35, 70), (70, 150), (150, 300), (300, 800)]


AGE = [("(0.0, 0.1]", "20\nminutes"), ("(0.1, 0.5]", "6\nhours"), ("(0.5, 2.0]", "1\nday"), ("(2.0, 5.0]", "3\ndays"), ("(5.0, 10.0]", "1\nweek"), ("(10.0, 20.0]", "2\nweeks"), ("(20.0, 60.0]", "30\ndays")]
INK, SOFT, GRID, GREY, GREEN = "#191919", "#666666", "#e6e6e6", "#8a8f98", "#0f7a55"


def ages(col):
    """Said and came by age of the forecast, complete record. col: "first" = depth as first reported, which is all a forecaster has; "depth" = as finally settled."""
    from .oafrecord import tell
    F = "AUGUR_DATA/oaf/"; r = pd.read_parquet(F + "record.parquet"); r["first"] = r.id.map(pd.read_parquet(F + "exam_full.parquet").drop_duplicates("id").set_index("id").depth); s = r[~r.own & (r.s == 30) & (r.M == r.floor) & r.y.notna()].sort_values("made"); b = pd.cut(s.w, [0, .1, .5, 2, 5, 10, 20, 60]).astype(str)
    return {k: {**{a: tell(s[m & (b == a)].groupby("id").first().reset_index()) for a, _ in AGE}, "first version": tell(s[m].groupby("id").first().reset_index())} for k, m in (("shallow", s[col] < 70), ("deep", s[col] >= 70))}


def tables():
    z = pd.read_parquet("AUGUR_DATA/oaf/deep_world.parquet"); J = {"world": {f"{a}-{b}": ratio(z[(z.depth >= a) & (z.depth < b)]) for a, b in BANDS}}
    r = json.loads((OUT / "results_record.json").read_text()); J["bigger"] = r["equal or bigger within 7 days"]; J["ages"], J["ages by final depth"] = ages("first"), ages("depth")
    (OUT / "tables_deep.json").write_text(json.dumps(J, indent=1), encoding="utf8"); return J


def pair(ax, X, rows, top, fmt="{:.0f}", lab=("Official forecasts said", "Really came")):
    for i, (s, c) in zip(X, rows):
        for dx, v, col, n in ((-.2, s, GREY, lab[0]), (.2, c, GREEN, lab[1])): ax.bar(i + dx, v, width=.37, color=col, label=n if i == X[0] else None); ax.text(i + dx, v + top * .015, (fmt if v % 1 and v < 15 else "{:.0f}").format(v), ha="center", fontsize=11, color=INK)
    ax.set_ylim(0, top)


def finish(fig, axes, note, out):
    for ax in axes: ax.set_facecolor("white"); ax.tick_params(colors=SOFT, length=0, labelsize=10, pad=6); ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True); [s.set_visible(False) for s in ax.spines.values()]
    fig.text(.02, .012, note, fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .04, 1, 1), w_pad=2.5); fig.savefig(out, facecolor="white"); print(out)


def draw(J, folder):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); head = dict(loc="left", fontsize=13, color=INK, fontweight="bold", pad=12); leg = dict(frameon=False, loc="upper left", ncol=2, fontsize=10.5, labelcolor=INK, handlelength=1, borderaxespad=0)
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 5.1), dpi=150, gridspec_kw=dict(width_ratios=[1, 1.7])); g = J["bigger"]
    pair(a, [0, 1], [(g[k]["said"], g[k]["came"]) for k in ("archive", "complete")], 20, "{:.1f}"); a.set_xticks([0, 1], [f"What a normal\nsearch shows\n{g['archive']['quakes']} quakes", f"With the deleted\nforecasts\n{g['complete']['quakes']} quakes"]); a.set_yticks([0, 5, 10, 15]); a.set_title("An equal or bigger quake\nwithin a week: number of quakes", **head); a.legend(**{**leg, "ncol": 1})
    q = J["ages"]["shallow"]; pair(b, list(range(7)), [(q[k]["said"], q[k]["came"]) for k, _ in AGE], 108); b.set_xticks(range(7), [n for _, n in AGE]); b.set_yticks([0, 25, 50, 75, 100]); b.set_title("Shallow quakes with an aftershock in the next 30 days,\nby age of the forecast, complete record", **head)
    finish(fig, (a, b), "US quakes since January 2025. Said: the sum of the official chances. Right: aftershocks of the smallest size the network sees reliably (3, 4 or 5, by region).", Path(folder) / "aftershock-record.png")
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 5.1), dpi=150, gridspec_kw=dict(width_ratios=[1.9, 1])); W = list(J["world"].values())
    for i, r in enumerate(W):
        for dx, k, c, n in ((-.2, "said", GREY, "What the official method says"), (.2, "came", GREEN, "What came")): a.bar(i + dx, r[k] * 100, width=.37, color=c, label=n if i == 0 else None); a.text(i + dx, r[k] * 100 + 1, f"{r[k]:.0%}", ha="center", fontsize=11, color=INK)
    a.set_xticks(range(len(W)), [f"{'under 35' if x == 0 else f'{x} to {y}' if y < 800 else '300 and more'} km\n{r['quakes']} quakes" for (x, y), r in zip(BANDS, W)]); a.set_ylim(0, 68); a.set_yticks([0, 20, 40, 60], ["0", "20%", "40%", "60%"]); a.set_title("Chance of a magnitude 5 aftershock within a month,\nafter quakes of magnitude 6 and more, by depth", **head); a.legend(**leg)
    q = J["ages"]["deep"]; pair(b, [0, 1, 2, 3], [(q[k]["said"], q[k]["came"]) for k, _ in AGE[:4]], 12, "{:.1f}"); b.set_xticks(range(4), [n for _, n in AGE[:4]]); b.set_yticks([0, 5, 10]); b.set_title("US forecasts for deep quakes: number\nwith an aftershock in the next 30 days", **head)
    finish(fig, (a, b), "Left: 1,590 quakes outside the US, 2010 to 2026. Right: US quakes first reported 70 km down or deeper, January 2025 to November 2026, by age of the forecast (31 quakes, then 30).", Path(folder) / "deep-aftershocks.png")


if __name__ == "__main__": J = tables(); draw(J, sys.argv[1] if len(sys.argv) > 1 else R / "public_repo/findings/img")
