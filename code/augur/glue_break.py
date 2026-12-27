"""Attacks on F348 (after the exam): same forecast level with and without a price under zero; the hour the price crosses zero; wrong-day price; power not made; each year"""
import json
import numpy as np, pandas as pd
from . import glue as G
from .together import boot
O = {}; a = pd.Timestamp("2024-01-01"); X = {k: G.data(k, "2026-12-21") for k in ("wind", "solar")}; BIG = "DE NL DK ES FR BE GR PL SE FI AT IT PT IE".split()
for k, x in X.items():
    z = x[(x.d >= a) & (x.e.abs() < 6)].copy(); z["lev"] = z.groupby("c").p.transform(lambda s: pd.qcut(s, 20, labels=False, duplicates="drop")); z["low"] = z.pr <= 1; z["miss"] = z.a - z.mid
    g = z.groupby(["c", "lev", "low"]).agg(s=("miss", "sum"), m=("mid", "sum"), n=("miss", "size")).unstack("low"); g = g[(g["n"].min(axis=1) >= 20)]; w = g["m"][True]; q = pd.DataFrame(dict(w=w, y=w * g["s"][True] / g["m"][True], n=w * g["s"][False] / g["m"][False])).groupby("c").sum(); O[f"{k}: same country and forecast level, came short at price<=1 and at higher prices"] = {c: [round(float(r.y / r.w), 3), round(float(r.n / r.w), 3)] for c, r in q.iterrows() if c in BIG} | {"all": [round(float(q.y.sum() / q.w.sum()), 3), round(float(q.n.sum() / q.w.sum()), 3)]}
    P = z.drop_duplicates(["d", "h"]).pivot(index="d", columns="h", values="pr"); first = {}      # first hour of the day at or under zero after at least three hours above 5
    for d, r in P.iterrows():
        v = r.values
        for h in range(3, 24):
            if v[h] <= 0 and np.nanmin(v[h - 3:h]) > 5: first[d] = h; break
    z["rel"] = z.h - z.d.map(first); s = z[z.c.isin(["DE", "NL", "DK", "BE"]) & z.rel.between(-4, 5)].groupby("rel")[["miss", "mid"]].sum(); O[f"{k}: hours around the moment the price goes under zero, West ({len(first)} days)"] = {int(i): round(float(v), 3) for i, v in (s.miss / s.mid).items()}
    s = z[z.pr <= 0].assign(y=lambda t: t.d.dt.year).groupby("y")[["a", "f", "mid"]].sum() / 1e6; O[f"{k}: TWh missing against the official forecast, hours at zero or less"] = {int(y): [round(float(r.f - r.a), 2), round(float(r.f), 1)] for y, r in s.iterrows()}
    n = z.drop_duplicates(["d", "h"]); O["share of hours with a German price at zero or less"] = {int(y): round(float((g.pr <= 0).mean()), 3) for y, g in x.drop_duplicates(["d", "h"]).groupby(x.d.dt.year)} if k == "wind" else O["share of hours with a German price at zero or less"]
st = list(pd.date_range("2024-01-01", "2026-07-01", freq="6MS")); x = X["wind"]; days = x.d.drop_duplicates().sort_values().values; r = np.random.default_rng(3)
key = ["eu", "eu_max", "own", "west", "pr"]; sw = x.copy(); src = x[["c", "d", "h", *key]].copy(); mp = {}      # what the others say, taken from another day of the same month and kind of day
kd = pd.DataFrame(dict(d=days)); kd["g"] = kd.d.dt.year * 100 + kd.d.dt.month; kd["we"] = kd.d.dt.dayofweek >= 5
for _, g in kd.groupby(["g", "we"]): mp |= dict(zip(g.d, r.permutation(g.d.values)))
src["d"] = src.d; t = x[["c", "d", "h"]].copy(); t["d"] = pd.to_datetime(t.d.map(mp)); t = t.merge(src, on=["c", "d", "h"], how="left"); use = (x.eu > .4) | (x.pr <= 1)
for c in key: sw[c] = t[c].values
def walk2(x, F, use):
    P = pd.Series(np.nan, x.index); learn = (x.e.abs() < 4) & ((x.eu > .3) | (x.pr < 20))
    for s in st:
        tr = (x.d < s - pd.Timedelta(days=2)) & learn; te = (x.d >= s) & (x.d < s + pd.DateOffset(months=6)); P[te] = 0.; te &= use; P[te] = G.lgb.LGBMRegressor(**{**G.BASE, "num_leaves": 15, "min_child_samples": 800, "n_estimators": 200}).fit(x.loc[tr, F], x.e[tr]).predict(x.loc[te, F])
    return P
P = walk2(sw, G.NEAR + ["pr"], use); i = P.notna(); sc = (x.a - x.mid).abs().groupby(x.c).transform("mean"); u = ((x.a - np.maximum(x.mid + P * x.m, 0)).abs() / sc)[i]; o = ((x.a - x.mid).abs() / sc)[i]; m = (x.pr <= 1)[i]; O["wind: what the others say taken from another day (placebo), hours at price<=1"] = boot(u[m].groupby(x.d[i][m]).sum().values, o[m].groupby(x.d[i][m]).sum().values, L=7); O["the same, all hours"] = boot(u.groupby(x.d[i]).mean().values, o.groupby(x.d[i]).mean().values)
(G.OUT / "attack.json").write_text(json.dumps(O, indent=1), encoding="utf8", newline="\n"); [print(k, v) for k, v in O.items()]
