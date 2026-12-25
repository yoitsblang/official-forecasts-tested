"""Tables and the picture for the TV finding (F312).   python -m augur.tv_chart"""
import collections, json
from pathlib import Path
from . import tvshows as V

R = Path(__file__).resolve().parents[1]


def tables():
    X = V.rows(); s = lambda L: [len(L), round(sum(x["back"] for x in L) / len(L), 3)] if L else [0, None]; O = {}; L = [x for x in X if 2019 <= x["end"].year <= 2024]
    O["year_first"] = {y: s([x for x in X if x["end"].year == y and x["s"] == 1]) for y in range(2012, 2025)}; O["year_later"] = {y: s([x for x in X if x["end"].year == y and x["s"] > 1]) for y in range(2012, 2025)}
    O["season"] = {k: s([x for x in L if min(6, x["s"]) == k]) for k in range(1, 7)}; H = collections.Counter(x["home"] for x in L); O["home"] = {h: s([x for x in L if x["home"] == h]) + s([x for x in L if x["home"] == h and x["s"] == 1]) for h, n in H.most_common(22)}
    O["us_kind"] = {k: s([x for x in L if x["land"] in ("US", "world") and x["web"] == w]) for k, w in (("channel", False), ("streaming", True))}; O["length"] = {k: s([x for x in L if x["s"] > 1 and a <= x["n"] <= b]) for k, a, b in (("up to 6", 1, 6), ("7 to 9", 7, 9), ("10 to 13", 10, 13), ("14 and more", 14, 999))}
    O["cut"] = {k: s([x for x in L if x["prev"] and f(x["n"] / x["prev"])]) for k, f in (("cut by a quarter or more", lambda r: r <= .75), ("about the same", lambda r: .75 < r < 1.25), ("longer by a quarter or more", lambda r: r >= 1.25))}; O["gap"] = {k: s([x for x in L if x["gap"] and a <= x["gap"] < b]) for k, a, b in (("under a year", 0, 365), ("1 to 2 years", 365, 730), ("over 2 years", 730, 9999))}
    (R / "research/tvshows/tables.json").write_text(json.dumps(O, indent=1), encoding="utf8"); return O


def draw(O, out="public_repo/findings/img/tv-renewals.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(10.5, 5.6), dpi=150); Y = list(range(2012, 2025))
    for k, c, n in (("year_later", "#257de0", "Season two or later"), ("year_first", "#f47230", "First season")):
        v = [100 * O[k][y][1] for y in Y]; ax.plot(Y, v, color=c, lw=2, marker="o", ms=7, mec="white", mew=1.5); ax.text(2024.2, v[-1], f"{v[-1]:.0f}%  {n}", va="center", fontsize=11, color=INK); ax.text(2011.8, v[0], f"{v[0]:.0f}%", va="center", ha="right", fontsize=11, color=INK)
    ax.set_xlim(2011.2, 2026.6); ax.set_ylim(0, 80); ax.set_xticks(Y[::2], Y[::2], fontsize=10.5, color=SOFT); ax.set_yticks([0, 20, 40, 60, 80], ["0", "20%", "40%", "60%", "80%"], fontsize=10.5, color=SOFT); ax.grid(axis="y", color="#e4e4e4", lw=.8); ax.set_axisbelow(True); ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]
    fig.suptitle("Fewer TV shows come back within two years", x=.02, ha="left", fontsize=15, fontweight="bold", color=INK, y=.975); fig.text(.02, .895, "Share of finished seasons followed by another within two years, by the year the season ended", fontsize=11, color=SOFT)
    fig.text(.02, .015, "Scripted English-language shows that started since 2010, up to seasons that ended by December 1, 2024. Data: TVmaze (CC BY-SA).", fontsize=9, color=SOFT); fig.tight_layout(rect=(0, .035, 1, .88)); fig.savefig(R / out, facecolor="white"); print(out)


if __name__ == "__main__": O = tables(); draw(O); [print(k, v) for k, v in O.items()]
