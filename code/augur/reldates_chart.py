"""Tables and picture for the release date finding (F320).   python -m augur.reldates_chart"""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]; F = R / "research/releasedates/tables.json"; N = ["up to 30", "31 to 90", "91 to 180", "181 to 365", "more than 365"]


def tables():
    import numpy as np, pandas as pd
    from . import reldates as L
    T = pd.read_parquet(L.D / "promises.parquet"); T = T[T.due <= "2026-12-10"]; T["b"] = pd.cut(T.ahead, L.BINS, labels=N); out = {}; r = np.random.default_rng(1)
    def span(q):
        g = q.groupby("key").near.agg(["sum", "size"]).values; m = [(lambda x: x[0] / x[1])(g[r.integers(0, len(g), len(g))].sum(0)) for _ in range(1000)]; return [round(float(v), 3) for v in np.percentile(m, [2.5, 97.5])]
    for name, a, b in (("exam", "2021-01-01", "2025-10-01"), ("practice", "2012-01-01", "2018-12-31"), ("pandemic", "2019-04-01", "2020-12-31")):
        E = T[T.snap.between(a, b)]; out[name] = {}
        for k in ("film", "game"):
            for c, q in E[E.kind == k].groupby("b", observed=True):
                if len(q) < 40: continue
                s = q[q.what == "slipped"].slip; out[name].setdefault(k, {})[c] = dict(n=len(q), titles=int(q.key.nunique()), week=round(float(q.near.mean()), 3), range=span(q), same=round(float((q.what == "held").mean()), 3), later=round(float((q.what == "slipped").mean()), 3), earlier=round(float((q.what == "earlier").mean()), 3), gone=round(float((q.what == "gone").mean()), 3), slip_middle=float(s.median()))
    F.write_text(json.dumps(out, indent=1), encoding="utf8"); return out


def draw(out="public_repo/findings/img/release-dates.png"):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    T = json.loads(F.read_text(encoding="utf8"))["exam"]; INK, SOFT = "#191919", "#666666"; plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"]}); fig, ax = plt.subplots(figsize=(8.4, 4.9), dpi=200)
    ax.set_ylim(0, 100); ax.set_xlim(-.25, 4.45)
    for k, col, lab in (("film", "#2a78d6", "Films"), ("game", "#eb6834", "Video games")):
        y = [100 * T[k][n]["week"] for n in N if n in T[k]]; x = range(len(y)); lo = [100 * T[k][n]["range"][0] for n in N if n in T[k]]; hi = [100 * T[k][n]["range"][1] for n in N if n in T[k]]
        ax.fill_between(x, lo, hi, color=col, alpha=.12, lw=0); ax.plot(x, y, color=col, lw=2, marker="o", ms=8, mec="white", mew=1.6)
        o = T["film" if k == "game" else "game"]; up = [v > 100 * o.get(N[i], dict(week=1))["week"] for i, v in enumerate(y)]
        for i, v in enumerate(y):
            if i: ax.annotate(f"{v:.0f}%", (i, v), (0, 13 if up[i] else -21), textcoords="offset points", ha="center", fontsize=12.5, fontweight="bold", color=INK)
        ax.annotate(lab, (len(y) - 1, y[-1]), (12, 2 if k == "game" else 6), textcoords="offset points", fontsize=12, color=INK, va="center")
    ax.annotate(f"{100 * T['film'][N[0]]['week']:.0f}% and {100 * T['game'][N[0]]['week']:.0f}%", (0, 92), (0, -21), textcoords="offset points", ha="center", fontsize=12.5, fontweight="bold", color=INK)
    ax.set_xticks(range(5), N, fontsize=11, color=INK); ax.set_xlabel("Days until the announced date", fontsize=11, color=SOFT); ax.set_yticks([0, 25, 50, 75, 100], ["0", "25", "50", "75", "100%"], fontsize=10, color=SOFT); ax.grid(axis="y", color="#e8e8e8", lw=.8); ax.set_axisbelow(True); [s.set_visible(False) for s in ax.spines.values()]; ax.tick_params(length=0)
    n = sum(v["n"] for k in T.values() for v in k.values()); fig.suptitle("The further away the date, the less it holds", x=.03, ha="left", fontsize=15.5, fontweight="bold", color=INK, y=.975); fig.text(.03, .875, f"Share released within a week of the announced day. {n:,} announced dates, January 2021 to October 2025.", fontsize=10.5, color=SOFT); fig.text(.03, .02, "Wikipedia's lists of American films and of video games, as they stood each quarter. Shaded: 95% range.", fontsize=9, color=SOFT); fig.subplots_adjust(left=.075, right=.955, top=.81, bottom=.175); fig.savefig(R / out); print(out)


if __name__ == "__main__": print(json.dumps(tables()["pandemic"])[:900]); draw()
