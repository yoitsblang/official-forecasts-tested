"""Forecasts that talk to each other (F348, plan in research/glue/PLAN.md; world model step 2 of the build)
When wind and sun together promise a large part of Europe's demand, part of it is switched off. A wind forecast alone cannot see that; with the forecasts of demand, sun and the neighbors beside it, it can.

  python -m augur.glue build | practice | exam"""
from __future__ import annotations
import json, sys
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd, lightgbm as lgb
from .together import E, AREA, boot

C = DATA / "together"; OUT = Path("research/glue"); KINDS = ("wind", "solar", "demand"); WEST = AREA["West"].split()
OWN = "p fr lp wid h dow mon code r28 r7".split(); CROSS = "eu eu_max eu_mean own own_max west rest d_eu s_own w_own e_hi hol".split()
BASE = dict(objective="l1", n_estimators=300, num_leaves=31, learning_rate=.05, min_child_samples=1000, subsample=.7, subsample_freq=1, colsample_bytree=.7, n_jobs=2, verbose=-1, seed=7)


def holidays(days):
    e = {2020: "04-12", 2021: "04-04", 2022: "04-17", 2023: "04-09", 2024: "03-31", 2025: "04-20", 2026: "04-05"}; H = {pd.Timestamp(f"{y}-{m}") + pd.Timedelta(days=k) for y, m in e.items() for k in (-2, 0, 1, 39, 50)}; return np.array([d in H or (d.month, d.day) in {(1, 1), (5, 1), (12, 25), (12, 26), (12, 24), (12, 31)} for d in days])


def build():
    q = {k: pd.read_parquet(E / f"scored_{k}.parquet") for k in KINDS}
    for k in q: x = q[k]; q[k] = x[(x.d >= "2020-10-01") & (x.c != "UK")].reset_index(drop=True)
    j = ["c", "d", "h"]; g = q["demand"][j + ["mid"]].rename(columns=dict(mid="D"))
    for k in ("wind", "solar"): g = g.merge(q[k][j + ["mid"]].rename(columns=dict(mid=k)), on=j, how="left")
    g["G"] = g.wind.fillna(0) + g.solar.fillna(0); g["own"] = (g.G / g.D).clip(0, 5); s = lambda m: (lambda z: z.G / z.D)(g[m].groupby(["d", "h"])[["G", "D"]].sum()); al = pd.DataFrame(dict(eu=s(g.D > 0), west=s(g.c.isin(WEST)))); z = g.groupby(["d", "h"])[["D"]].sum(); m = z.D.rolling(24 * 365, min_periods=600).mean(); al["d_eu"] = z.D / m; al = al.reset_index(); dd = al.groupby("d").eu.agg(eu_max="max", eu_mean="mean").reset_index(); al = al.merge(dd, on="d"); o = g.groupby(["c", "d"]).own.max().rename("own_max").reset_index(); L = []
    for k in KINDS:
        x = q[k].merge(al, on=["d", "h"], how="left").merge(g[j + ["own", "wind", "solar", "D"]], on=j, how="left").merge(o, on=["c", "d"], how="left"); x["p"] = x.mid / x.m; x["fr"] = x.f / x.m; x["lp"] = x["lean"] / x.m; x["wid"] = (x.hi - x.lo) / x.m; x["e"] = (x.a - x.mid) / x.m; x["dow"] = x.d.dt.dayofweek; x["mon"] = x.d.dt.month; x["s_own"] = x.solar / x.D; x["w_own"] = x.wind / x.D
        x["rest"] = x.eu - x.own; days = pd.date_range("2020-10-01", "2026-12-21"); H = pd.Series(holidays(days).astype(int), days); x["hol"] = x.d.map(H)
        r = x.groupby(["c", "d"]).e.mean().unstack(0).reindex(days); hi = x[x.eu > .4].groupby(["c", "d"]).e.agg(["sum", "size"]).unstack(0).reindex(days).fillna(0)      # what happened until the day before yesterday: on average, and in hours when Europe had plenty
        for n, v in dict(r28=r.rolling(28, min_periods=7).mean().shift(2), r7=r.rolling(7, min_periods=3).mean().shift(2), e_hi=(hi["sum"].rolling(120, min_periods=1).sum() / (hi["size"].rolling(120, min_periods=1).sum() + 48)).shift(2)).items(): v.columns.name = "c"; v.index.name = "d"; x = x.merge(v.stack().rename(n).reset_index(), on=["c", "d"], how="left")
        x["kind"] = k; L.append(x[["kind", "c", "d", "h", "a", "f", "m", "mid", "e", "p", "fr", "lp", "wid", "dow", "mon", "r28", "r7", *[c for c in CROSS]]])
    x = pd.concat(L, ignore_index=True); x[x.select_dtypes("float64").columns] = x.select_dtypes("float64").astype("float32"); x.to_parquet(C / "glue.parquet"); print(x.groupby("kind").size(), x.isna().mean().round(3).to_dict())


NEAR = "eu eu_max own west dow hol h wid p e_hi code".split(); ALONE = "p wid h dow code r28".split(); FULL = OWN + CROSS


def data(k, last):
    x = pd.read_parquet(C / "glue.parquet"); x = x[(x.d <= last) & (x.kind == k)].reset_index(drop=True); x["code"] = x.c.astype("category"); t = x.d + pd.to_timedelta(x.h - 1, unit="h"); x["pr"] = t.map(pd.read_parquet(C / "price_DE.parquet").eur)      # Germany's day-ahead price, public at 1 PM the day before
    return x


def walk(x, starts, F, plenty=True, months=6, cap=900000):
    """correction of our own forecast, learned only on days before each start. plenty: learned and used only where Europe has a lot of wind and sun, or the price is at or under zero"""
    P = pd.Series(np.nan, x.index); learn = (x.e.abs() < 4) & ((x.eu > .3) | (x.pr < 20) | (not plenty)); use = (x.eu > .4) | (x.pr <= 1) | (not plenty); o = dict(num_leaves=15, min_child_samples=800, n_estimators=200) if plenty else {}
    for s in starts:
        tr = ((x.d < s - pd.Timedelta(days=2)) & learn).values; te = ((x.d >= s) & (x.d < s + pd.DateOffset(months=months))).values; P[te] = 0.; te = te & use.values
        if tr.sum() > cap: tr = tr & (np.random.default_rng(7).random(len(x)) < cap / tr.sum())
        if te.any(): P[te] = lgb.LGBMRegressor(**{**BASE, **o}).fit(x.loc[tr, F], x.e[tr]).predict(x.loc[te, F])
    return P


def judge(x, P):
    """misses in shares of each country's typical miss; 95% ranges from blocks of four weeks (parts: of days with such hours)"""
    i = P["cross"].notna(); P = {k: p[i] for k, p in P.items()}; x = x[i]; sc = (x.a - x.mid).abs().groupby(x.c).transform("mean"); M = pd.DataFrame(dict(ours=(x.a - x.mid).abs() / sc, official=(x.a - x.f).abs() / sc, **{k: (x.a - np.maximum(x.mid + p * x.m, 0)).abs() / sc for k, p in P.items()})); d = M.groupby(x.d).mean(); y = d.index.year; R = dict(n=len(x), days=len(d))
    for k in d: R[f"cross against {k}"] = boot(d.cross.values, d[k].values) if k != "cross" else None
    R["years"] = {int(v): boot(d.cross[y == v].values, d.ours[y == v].values) for v in np.unique(y)}; new = np.maximum(x.mid + P["cross"] * x.m, 0)
    for n, m in {"over 40%": x.eu > .4, "over 50%": x.eu > .5, "price zero or less": x.pr <= 1, "price zero or less, West": (x.pr <= 1) & x.c.isin("DE NL DK BE".split()), "over 40% but price over 20": (x.eu > .4) & (x.pr > 20), "neither": (x.eu <= .4) & (x.pr > 1)}.items():
        if m.sum() < 200: continue
        e = M[m].groupby(x.d[m]).sum(); R[n] = dict(n=int(m.sum()), days=len(e), **{f"against {k}": boot(e.cross.values, e[k].values, L=7) for k in e if k != "cross"}, came_short=dict(before=round(float((x.a - x.mid)[m].sum() / x.mid[m].sum()), 4), after=round(float((x.a - new)[m].sum() / new[m].sum()), 4), official=round(float((x.a - x.f)[m].sum() / x.f[m].sum()), 4)))
    c = M.groupby(x.c).mean(); R["countries better"] = [int((c.cross < c.ours).sum()), len(c)]; R["by country"] = (100 * (1 - c.cross / c.ours)).round(1).to_dict(); b = pd.cut(x.pr, [-600, -20, -1, 1, 20, 60, 2000]); s = pd.DataFrame(dict(k=x.c, b=b.astype(str), z=x.a - x.mid, f=x.a - x.f, p=x.mid, q=x.f)); s = s[s.k.isin("DE NL DK BE FR ES".split())].groupby(["k", "b"])[["z", "f", "p", "q"]].sum(); R["came short by price, ours"] = (s.z / s.p).round(3).unstack().to_dict("index"); R["came short by price, official"] = (s.f / s.q).round(3).unstack().to_dict("index"); R["hours by price"] = b[x.c == "DE"].astype(str).value_counts().to_dict(); return R


def run(starts, last, f, kinds=KINDS):
    o = {}
    for k in kinds:
        g = data(k, last); pl = k != "demand"; P = dict(alone=walk(g, starts, ALONE if pl else OWN, pl), noprice=walk(g, starts, NEAR if pl else FULL, pl), cross=walk(g, starts, (NEAR if pl else FULL) + ["pr"], pl)); o[k] = judge(g, P); print(k, json.dumps(o[k]), flush=True); g.assign(**P)[["c", "d", "h", *P]].dropna().to_parquet(C / f"glue_{f.stem}_{k}.parquet")
    f.write_text(json.dumps(o, indent=1), encoding="utf8", newline="\n")


def practice(): run(list(pd.date_range("2022-07-01", "2023-07-01", freq="6MS")), "2023-12-31", OUT / "practice.json")


def exam():
    f = OUT / "exam.json"; assert not f.exists(), "already opened"; run(list(pd.date_range("2024-01-01", "2026-07-01", freq="6MS")), "2026-12-21", f)


if __name__ == "__main__": OUT.mkdir(parents=True, exist_ok=True); {"build": build, "practice": practice, "exam": exam}[sys.argv[1]]()
