"""F359: no heat in New York: does the weather on inspection day decide the complaint?
python -m augur.heatday practice | exam      plan: research/heatday/PLAN.md"""
import json
import sys
from pathlib import Path
from .paths import DATA

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "research" / "heatday"
DATA = DATA / "heatday"
SEASONS = {"practice": [2021, 2022, 2023], "exam": [2024, 2025]}
VISIT = ["violation", "no violation", "heat not required"]
LINE = 55


def temps():
    t = pd.read_csv(DATA / "nyc_raw.csv", na_values="M").dropna()
    t["valid"] = pd.to_datetime(t.valid).astype("datetime64[ns]")
    return t.drop_duplicates("valid").sort_values("valid").reset_index(drop=True)


def nearest(when, t):
    """the reading nearest to each time, at most 90 minutes away"""
    a = pd.DataFrame({"valid": pd.to_datetime(when.values).astype("datetime64[ns]"), "i": np.arange(len(when))}).sort_values("valid")
    m = pd.merge_asof(a, t, on="valid", direction="nearest", tolerance=pd.Timedelta("90min"))
    return m.sort_values("i").tmpf.values


def ahead(rec, t, lo=24, hi=72):
    """mean daytime (6 AM to 10 PM) temperature lo to hi hours after the complaint"""
    h = t.set_index("valid").tmpf.resample("1h").mean().interpolate(limit=6)
    day = (h.index.hour >= 6) & (h.index.hour < 22)
    s, n = np.cumsum(np.r_[0, np.where(day, h.fillna(0), 0)]), np.cumsum(np.r_[0, day.astype(int)])
    i = ((rec - h.index[0]) / pd.Timedelta("1h")).astype(int).values
    a, b = np.clip(i + lo, 0, len(h)), np.clip(i + hi, 0, len(h))
    return (s[b] - s[a]) / np.maximum(n[b] - n[a], 1)


def forecast(rec, lo=24, hi=66, delay=5):
    """mean daytime temperature lo to hi hours after the complaint, from the newest forecast at least `delay` hours old"""
    f = pd.concat([pd.read_csv(p, usecols=["runtime", "ftime", "tmp"]) for p in sorted((DATA / "mos").glob("*.csv"))]).dropna()
    f["run"], f["at"] = pd.to_datetime(f.runtime), pd.to_datetime(f.ftime)
    f = f.drop_duplicates(["run", "at"]).sort_values(["run", "at"])
    f["loc"] = f["at"].dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None)
    f["day"] = (f["loc"].dt.hour >= 6) & (f["loc"].dt.hour < 22)
    f["ahead"] = (f["at"] - f.run) / pd.Timedelta("1h")
    runs = f.run.drop_duplicates().sort_values()
    utc = rec.dt.tz_localize("America/New_York", ambiguous=True, nonexistent="shift_forward").dt.tz_convert("UTC").dt.tz_localize(None)
    k = np.searchsorted(runs.values, (utc - pd.Timedelta(hours=delay)).values.astype(runs.values.dtype), side="right") - 1
    use = pd.Series(runs.values[np.clip(k, 0, None)], index=rec.index)
    old = ((utc - use) / pd.Timedelta("1h")).round().clip(0, 200).astype(int)
    d = f[f.day]
    key = pd.DataFrame({"run": use, "old": old})
    need = key.drop_duplicates()
    got = {}
    by = {r: (g.ahead.values, g.tmp.values) for r, g in d.groupby("run")}
    for r, o in zip(need.run, need.old):
        a, t = by.get(r, (np.array([]), np.array([])))
        m = (a >= o + lo) & (a <= o + hi)
        got[(r, o)] = t[m].mean() if m.sum() >= 6 and o <= 24 else np.nan
    return np.array([got[z] for z in zip(key.run, key.old)])


def load(part, kinds=("NO HEAT", "NO HOT WATER")):
    x = pq.read_table("AUGUR_DATA/repairs/c.parquet", filters=[("cat", "==", "HEAT/HOT WATER")],
                      columns=["b", "boro", "wide", "code", "rec", "end", "why", "dup", "minor"]).to_pandas()
    x["season"] = x.rec.dt.year - (x.rec.dt.month < 9)
    m = x.rec.dt.month
    x = x[x.season.isin(SEASONS[part]) & ((m >= 10) | (m <= 5)) & ~x.dup.astype(bool) & x.code.isin(kinds)].copy()
    age = (x.end - x.rec).dt.total_seconds() / 3600
    em = x.end.dt.month
    x = x[(age > 0) & (age <= 14 * 24) & ((em >= 10) | (em <= 5))].copy()
    x["why"] = x.why.astype(str)
    x["code"] = x.code.astype(str)
    t = temps()
    x["tv"] = nearest(x.end, t)
    x["tc"] = nearest(x.rec, t)
    x["ta"] = ahead(x.rec, t)
    x["fa"] = forecast(x.rec)
    x["day"] = (x.end.dt.hour >= 6) & (x.end.dt.hour < 22)
    x["visit"] = x.why.isin(VISIT)
    x["viol"] = (x.why == "violation").astype(float)
    x["notreq"] = (x.why == "heat not required").astype(float)
    x["week"] = x.end.dt.strftime("%G%V")
    x["month"] = x.rec.dt.month
    return x


def jump(d, y, w=None, line=LINE, half=10):
    """jump at the line: straight lines on both sides; readings at the line itself left out"""
    d = d[(d.tv - line).abs().between(.5, half)]
    z = d.tv.values - line
    up = (z > 0).astype(float)
    X = np.c_[np.ones(len(z)), up, z, z * up]
    w = np.ones(len(z)) if w is None else w
    return float(np.linalg.lstsq(X * np.sqrt(w)[:, None], d[y].values * np.sqrt(w), rcond=None)[0][1])


def boot(d, f, n=300, seed=1):
    r = np.random.default_rng(seed)
    g = {k: v for k, v in d.groupby("week")}
    ks = list(g)
    v = [f(pd.concat([g[k] for k in r.choice(ks, len(ks))])) for _ in range(n)]
    return [round(float(q), 4) for q in np.nanpercentile(v, [2.5, 97.5])]


def ols(d, y, cols, by):
    """slope(s) with the groups in `by` held equal"""
    a = d[[y] + cols].astype(float) - d.groupby(by)[[y] + cols].transform("mean")
    return np.linalg.lstsq(a[cols].values, a[y].values, rcond=None)[0]


def study(part):
    x = load(part)
    res = {"part": part, "n": len(x)}
    h, w = x[x.code == "NO HEAT"], x[x.code == "NO HOT WATER"]
    v = h[h.visit & h.day & h.tv.notna()]
    vw = w[w.visit & w.day & w.tv.notna()]
    night = h[h.visit & ~h.day & h.tv.notna()]
    res["visits"] = {"heat day": len(v), "heat night": len(night), "water day": len(vw)}
    print(res)
    bins = [-20, 25, 30, 35, 40, 45, 48, 50, 51, 52, 53, 54, 55, 56, 57, 58, 60, 62, 65, 70, 100]
    for name, d in [("NO HEAT by day", v), ("NO HEAT at night", night), ("NO HOT WATER by day", vw)]:
        c = pd.cut(d.tv, bins, right=False)
        g = d.groupby(c, observed=True).agg(n=("viol", "size"), violation=("viol", "mean"), not_required=("notreq", "mean")).round(3)
        print("\n" + name + "\n" + g.to_string())
        res[name] = {str(k): r for k, r in g.to_dict("index").items()}
    for name, d in [("heat", v), ("water", vw)]:
        for y in ("viol", "notreq"):
            res[f"jump {name} {y}"] = [round(jump(d, y), 4), *boot(d, lambda q: jump(q, y))]
            print("jump", name, y, res[f"jump {name} {y}"])
    print("false lines", {k: round(jump(v, "viol", line=k, half=5), 3) for k in (40, 45, 50, 55, 60, 65)})
    a = h[h.ta.notna() & h.tc.notna()].copy()
    a["f"] = pd.cut(a.ta, [-20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 100], right=False)
    s = a.groupby(["f", "why"], observed=True).size().unstack().fillna(0)
    s = s.div(s.sum(1), axis=0).round(3).assign(n=a.groupby("f", observed=True).size())
    print("\nALL no-heat complaints by the mean daytime temperature 24 to 72 hours later\n" + s.to_string())
    res["ahead"] = {str(k): r for k, r in s.to_dict("index").items()}
    a["warm"] = (a.ta >= LINE).astype(float)
    a["tb"] = (a.tc // 5).astype(int)
    a["ms"] = a.season * 100 + a.month
    res["warm ahead, same complaint temperature and month"] = [round(float(ols(a, "viol", ["warm"], ["tb", "ms"])[0]), 4),
                                                            *boot(a, lambda q: ols(q, "viol", ["warm"], ["tb", "ms"])[0], 150)]
    res["warm ahead, same building and season"] = round(float(ols(a, "viol", ["warm", "tc"], ["b", "season"])[0]), 4)
    print({k: r for k, r in res.items() if k.startswith("warm")})
    B, L = [-20, 35, 45, 55, 65, 120], ["under 35", "35-44", "45-54", "55-64", "65 up"]
    q = h[h.fa.notna() & h.tc.notna()].copy()
    q["F"], q["C"] = pd.cut(q.fa, B, right=False, labels=L), pd.cut(q.tc, B, right=False, labels=L)
    print("\nby the FORECAST known when complaining", len(q), "of", len(h), "| miss in degrees", round(float((q.fa - q.ta).abs().mean()), 2))
    g = q.groupby("F", observed=True).agg(n=("viol", "size"), violation=("viol", "mean"), fixed=("why", lambda s: (s == "said fixed").mean()), noaccess=("why", lambda s: (s == "no access").mean()), not_required=("notreq", "mean")).round(4)
    print(g.to_string())
    res["forecast"] = g.to_dict("index")
    p = q.pivot_table(index="C", columns="F", values="viol", observed=True).round(4)
    pn = q.pivot_table(index="C", columns="F", values="viol", aggfunc="size", observed=True)
    print("rows: temperature when complaining\n" + p.to_string() + "\n" + pn.to_string())
    res["forecast by now"] = {"share": p.to_dict("index"), "n": pn.to_dict("index")}
    q["warm"], q["tb"], q["ms"] = (q.fa >= LINE).astype(float), (q.tc // 5).astype(int), q.season * 100 + q.month
    ratio = lambda z: z[z.fa < 45].viol.mean() / z[z.fa >= LINE].viol.mean()
    res["cold forecast over warm forecast"] = [round(ratio(q), 3), *boot(q, ratio, 300)]
    res["warm forecast, same complaint temperature and month"] = [round(float(ols(q, "viol", ["warm"], ["tb", "ms"])[0]), 4), *boot(q, lambda z: ols(z, "viol", ["warm"], ["tb", "ms"])[0], 150)]
    res["seasons"] = {int(k): [round(z[z.fa < 45].viol.mean(), 4), round(z[z.fa >= LINE].viol.mean(), 4)] for k, z in q.groupby("season")}
    res["boroughs"] = {str(k): [round(z[z.fa < 45].viol.mean(), 4), round(z[z.fa >= LINE].viol.mean(), 4), len(z)] for k, z in q.groupby("boro", observed=True)}
    ww = w[w.fa.notna()]
    res["water, cold and warm forecast"] = [round(ww[ww.fa < 45].viol.mean(), 4), round(ww[ww.fa >= LINE].viol.mean(), 4), len(ww)]
    h = h.sort_values(["b", "rec"])
    prev, pend = h.groupby("b").why.shift(), h.groupby("b").end.shift()
    r = h[(prev == "heat not required") & ((h.rec - pend).dt.total_seconds() / 86400).between(0, 30) & h.fa.notna()]
    res["filed again after 'not required'"] = {"cold": [round(r[r.fa < 45].viol.mean(), 4), int((r.fa < 45).sum())], "warm": [round(r[r.fa >= LINE].viol.mean(), 4), int((r.fa >= LINE).sum())]}
    for k in list(res)[-8:]:
        if k != "forecast by now":
            print(k, res[k])
    big = [z for z in res["boroughs"].values() if z[2] > 10000]
    sh = lambda d, m: float(d[m].viol.mean())
    nr = [float(v[v.tv < 45].notreq.mean()), float(v[v.tv >= 57].notreq.mean())]
    vr, wr = sh(v, v.tv < 45) / sh(v, v.tv >= 57), sh(vw, vw.tv < 45) / sh(vw, vw.tv >= 57)
    c1, c2, j = res["cold forecast over warm forecast"], res["warm forecast, same complaint temperature and month"], res["jump heat notreq"]
    c3 = p.loc["35-44", "35-44"] / p.loc["35-44", "55-64"]
    c4 = res["water, cold and warm forecast"][0] / res["water, cold and warm forecast"][1]
    a8 = res["filed again after 'not required'"]
    c8 = a8["cold"][0] / a8["warm"][0]
    res["claims"] = {1: [bool(c1[0] >= 1.7 and c1[1] > 1.3), c1], 2: [bool(c2[0] <= -.01 and c2[2] < 0), c2], 3: [bool(c3 >= 1.6), c3], 4: [bool(c4 < 1.15), c4],
                     5: [bool(nr[0] < .03 and nr[1] >= .4), nr], 6: [bool(vr >= 1.5 and .75 <= wr <= 1.2), [vr, wr]],
                     7: [all(z[0] > z[1] for z in list(res["seasons"].values()) + big), len(big)], 8: [bool(c8 >= 1.7), c8], 9: [bool(j[0] >= .1 and j[1] > 0), j]}
    for k, z in res["claims"].items():
        print("claim", k, z)
    (OUT / f"{part}.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    study(sys.argv[1])
