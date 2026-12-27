"""F356, after the exam: why more in 2024 and 2025, and four tries to break it. python -m augur.tapflush_break"""
from .tapflush import *
a, b = load("practice"), load("exam"); d = pd.concat([a, b], ignore_index=True); Z = pd.read_parquet(D / "zip_lines.parquet"); r = np.random.default_rng(3)
b["m"] = b.date_collected.str[:7]; print("exam by quarter", b.groupby(pd.PeriodIndex(b.m, freq="Q").astype(str)).worse.agg(["size", "mean"]).round(3).T.to_dict())
# 1 same mix of ZIP codes as 2019-2022
w = a[a.y >= 2019].groupby("z").size() / (a.y >= 2019).sum()
for y in (2023, 2024, 2025): g = b[b.y == y].groupby("z").worse.mean(); k = w.index.intersection(g.index); print("1 same ZIP mix", y, round(float((g[k] * w[k]).sum() / w[k].sum()), 4), "plain", round(float(b[b.y == y].worse.mean()), 4))
d["lead"] = d.z.map(Z.lead); print("1b lead pipe share of the ZIP codes asking, by year", d.groupby("y").lead.mean().round(3).to_dict()); print("1c share of kits with a first bottle at zero", d.groupby("y").p1.apply(lambda x: (x < .5).mean()).round(3).to_dict())
# 2 second bottles shuffled inside the ZIP code: does the first bottle still say anything?
s = b.copy(); s["p2"] = s.groupby("z").p2.transform(lambda x: r.permutation(x.values)); f = lambda x, lo, hi, t: round(float((x.p2[(x.p1 >= lo) & (x.p1 < hi)] >= t).mean()), 4)
print("2 share with 10+ after the flush, first bottle 0 / 1 to 3 / 3 to 5 / 5 to 10; real", [f(b, *q, 10) for q in ((0, .5), (.5, 3), (3, 5), (5, 10))], "shuffled", [f(s, *q, 10) for q in ((0, .5), (.5, 3), (3, 5), (5, 10))])
# 3 bigger steps only
for t in (2, 5, 10): print("3 up by", t, "or more", round(float((b.p2 >= b.p1 + t).mean()), 4), "down", round(float((b.p2 <= b.p1 - t).mean()), 4))
# 4 without the retest kits; 5 without the single worst ZIP codes
q = b[b.p5.isna()]; print("4 without retests", len(q), round(float(q.worse.mean()), 4), "high missed by first (10, 15)", [round(float((q.p1[q.p2 >= t] < t).mean()), 3) for t in (10, 15)])
top = a.groupby("z").worse.agg(["mean", "size"]).query("size>=100").nlargest(10, "mean").index; q = b[~b.z.isin(top)]; print("5 without the ten worst ZIP codes", round(float(q.worse.mean()), 4), "3 to 5 ->", f(q, 3, 5, 10))
t = b[b.p5.notna()]; print("6 retests, means first/short/five", t[["p1", "p2", "p5"]].mean().round(1).to_dict(), "medians", t[["p1", "p2", "p5"]].median().to_dict(), "| 10+ at", [round(float((t[c] >= 10).mean()), 3) for c in ("p1", "p2", "p5")]); h = t[t.p2 >= 10]; print("  of 10+ after the short flush: still 10+ after five minutes", round(float((h.p5 >= 10).mean()), 3), "15+", round(float((h.p5 >= 15).mean()), 3))
P, z = place(a, b); print("worst ZIP codes named from 2014-2022, seen 2023-2025", b[b.z.isin(z)].groupby("z").worse.agg(["size", "mean"]).query("size>=100").sort_values("mean").tail(12).round(3).T.to_dict())
g = b.groupby(b.p1.clip(upper=12).round()).p2.agg(kits="size", ge5=lambda x: (x >= 5).mean(), ge10=lambda x: (x >= 10).mean(), ge15=lambda x: (x >= 15).mean()).round(3); print(g)
