"""The picture for "sun or clock": weekend power cuts around the fall clock change, and what share of each daily rhythm keeps to the sun.   python -m augur.sunclock_chart [curves]"""
import json, sys
from pathlib import Path
import numpy as np

R = Path(__file__).resolve().parents[1]; F = R / "research/calm/curves.json"


def curves():
    """new small cuts per 1,000 calm weekend county-days in each half hour of the wall clock, three weeks before and after the change, outside the West"""
    from augur.calm_look import calm, near
    D, E = calm(range(2018, 2026), None); D["near"], D["side"] = near(D); D = D[D.wk & (D.near != 0) & ~(D.fips // 1000).isin([4, 6, 8, 16, 30, 32, 35, 41, 49, 53, 56])]; E = E.merge(D[["k", "near", "side"]], on="k"); O = {}
    for s in ("fall", "spring"):
        for w, q in (("before", -1), ("after", 1)): d = D[(D.side == s) & (np.sign(D.near) == q)]; e = E[(E.side == s) & (np.sign(E.near) == q)]; O[f"{s} {w}"] = dict(sunrise=float(d.rise.mean()), days=len(d), cuts=len(e), rate=[round(float(x), 2) for x in np.bincount((e.clock // 30).astype(int).clip(0, 47), minlength=48) / len(d) * 1000])
    F.write_text(json.dumps(O), encoding="utf-8"); print({k: (v["sunrise"], v["days"], v["cuts"]) for k, v in O.items()})


def draw():
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    J = json.loads(F.read_text()); W = json.loads((R / "page_predictions/found.json").read_text()); INK, SOFT, GRID, BLUE, GREY = "#191919", "#666666", "#e6e6e6", "#257de0", "#9a9a9a"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]})
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 4.8), dpi=150, gridspec_kw=dict(width_ratios=[1.15, 1])); x = np.arange(48) / 2 + .25; hm = lambda m: f"{int(m // 60)}:{int(m % 60):02d}"
    sm = lambda v: np.convolve(np.r_[v[-1], v, v[0]], [.25, .5, .25], "valid")
    for k, c, n in (("fall before", GREY, "Three weeks before"), ("fall after", BLUE, "Three weeks after")): v = J[k]; a.plot(x, sm(v["rate"]), color=c, lw=2.2, solid_capstyle="round"); a.axvline(v["sunrise"] / 60, color=c, lw=1, ls=(0, (3, 3)))
    a.set_xlim(4, 13); a.set_ylim(0); top = a.get_ylim()[1] * 1.12; a.set_ylim(0, top); a.set_xticks([4, 6, 8, 10, 12], ["4 am", "6", "8", "10", "noon"]); a.text(J["fall before"]["sunrise"] / 60 + .08, top * .97, "sunrise " + hm(J["fall before"]["sunrise"]), color=SOFT, fontsize=9.5, va="top"); a.text(J["fall after"]["sunrise"] / 60 - .08, top * .97, "sunrise " + hm(J["fall after"]["sunrise"]), color=BLUE, fontsize=9.5, va="top", ha="right")
    a.set_title("Small power cuts, calm fall weekends", loc="left", fontsize=12, color=INK, fontweight="bold", pad=22); a.text(0, 1.035, "after the clocks go back, the morning wave comes earlier, with the sun", transform=a.transAxes, fontsize=10.5, color=SOFT)
    for y0, c, n in ((.955, GREY, "3 weeks before the change"), (.885, BLUE, "3 weeks after")): a.plot([9.9, 10.3], [top * y0] * 2, color=c, lw=2.2); a.text(10.4, top * y0, n, va="center", fontsize=10, color=INK)
    a.set_ylabel("New cuts per 1,000 county-days, each half hour", fontsize=10, color=SOFT)
    Q = [r for r in W["who"] if r[0] != "Deaths at home, Brazil"][::-1]
    for i, (n, v, lo, hi) in enumerate(Q): c = GREY if "cesarean" in n else BLUE; b.barh(i, 100 * v, height=.34, color=c); b.plot([100 * lo, 100 * hi], [i, i], color=INK, lw=1.4); b.text(0, i + .3, n, fontsize=10.5, color=INK, va="bottom"); b.text(100 * max(v, hi) + 3, i, f"{100 * v:.0f}%", fontsize=10.5, color=INK, va="center")
    b.set_xlim(0, 125); b.set_ylim(-.5, len(Q) - .2); b.set_yticks([]); b.set_xticks([0, 50, 100], ["0%\nkeeps to the clock", "50%", "100%\nkeeps to the sun"]); b.set_title("How much of the daily rhythm keeps to the sun", loc="left", fontsize=12, color=INK, fontweight="bold", pad=22); b.text(0, 1.035, "thin line: 95% range", transform=b.transAxes, fontsize=10.5, color=SOFT)
    for z in (a, b): z.set_facecolor("white"); z.tick_params(colors=SOFT, length=0, labelsize=10, pad=6); z.grid(axis="y" if z is a else "x", color=GRID, lw=.8); z.set_axisbelow(True); [s.set_visible(False) for s in z.spines.values()]
    fig.text(.05, .015, "US outside the West, 2018 to 2025 (EAGLE-I outage records). Brazil 2014 to 2024, births and deaths by minute (open health ministry files).", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .05, 1, 1), w_pad=2.5); out = R / "public_repo/findings/img/sun-or-clock.png"; fig.savefig(out, facecolor="white"); print(out)


if __name__ == "__main__": curves() if sys.argv[1:] == ["curves"] else draw()
