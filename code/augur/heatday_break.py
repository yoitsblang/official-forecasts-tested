"""Attacks on F359. python -m augur.heatday_break"""
import json

import numpy as np
import pandas as pd

from . import heatday as H


def two(d, col="fa"):
    c, w = d[d[col] < 45], d[d[col] >= H.LINE]
    return [round(float(c.viol.mean()), 4), round(float(w.viol.mean()), 4), len(c), len(w)]


def matched():
    """cold against warm forecast inside the same month and the same 2 degrees when complaining"""
    x = H.load("exam", ("NO HEAT", "NO HOT WATER", "NO HEAT AND NO HOT WATER"))
    x = x[x.fa.notna() & x.tc.notna() & ((x.fa < 45) | (x.fa >= H.LINE))].copy()
    x["tb"], x["ms"], x["warm"] = (x.tc // 2).astype(int), x.season * 100 + x.month, (x.fa >= H.LINE).astype(float)
    out = {}
    for k, d in x.groupby("code"):
        g = d.groupby(["ms", "tb", "warm"]).viol.agg(["mean", "size"]).unstack().dropna()
        w = g["size"].min(axis=1)
        f = lambda q: H.ols(q, "viol", ["warm"], ["ms", "tb"])[0]
        out[k] = [round(float((g["mean"][z] * w).sum() / w.sum()), 4) for z in (0.0, 1.0)] + [round(float(f(d)), 4), *H.boot(d, f, 150)]
    return out


def main():
    R = {}
    t = H.temps()
    x = H.load("exam", ("NO HEAT", "NO HEAT AND NO HOT WATER"))
    h = x[(x.code == "NO HEAT") & x.fa.notna() & x.tc.notna()].copy()
    h["tb"], h["ms"] = (h.tc // 5).astype(int), h.season * 100 + h.rec.dt.month
    R["1 month by month"] = {int(m): two(g) for m, g in h.groupby("month")}
    # the weather outside the visiting window must not matter once the window is held equal
    h["before"], h["late"] = H.ahead(h.rec, t, -72, -24), H.ahead(h.rec, t, 120, 168)
    z = h.dropna(subset=["before", "late"])
    b = H.ols(z, "viol", ["ta", "before", "late", "tc"], ["ms"])
    R["2 change in points per 10 degrees warmer: next days, days before, 5 to 7 days later, now"] = [round(float(v) * 1000, 2) for v in b]
    R["2 ranges"] = {n: [round(q * 1000, 2) for q in H.boot(z, lambda d, i=i: H.ols(d, "viol", ["ta", "before", "late", "tc"], ["ms"])[i], 100)] for i, n in enumerate(("next days", "before", "later", "now"))}
    h["warm"] = (h.fa >= H.LINE).astype(float)
    R["3 same building, season and month"] = [round(float(H.ols(h, "viol", ["warm"], ["b", "ms"])[0]), 4), *H.boot(h, lambda d: H.ols(d, "viol", ["warm"], ["b", "ms"])[0], 60)]
    v = h[h.visit]
    R["4 visited only"] = two(v)
    R["4 without 'said fixed'"] = two(h[h.why != "said fixed"])
    R["5 one flat only / whole building"] = [two(h[~h.wide]), two(h[h.wide])]
    R["6 no heat and no hot water"] = two(x[(x.code != "NO HEAT") & x.fa.notna()])
    R["7 hours to closing, cold and warm forecast"] = [round(float(((g.end - g.rec).dt.total_seconds() / 3600).median()), 1) for g in (h[h.fa < 45], h[h.fa >= H.LINE])]
    few = h.groupby("b").b.transform("size")
    R["8 buildings with one or two complaints / ten or more"] = [two(h[few <= 2]), two(h[few >= 10])]
    R["10 same month and temperature: cold, warm, difference, range"] = matched()
    # this winter
    H.SEASONS["now"] = [2026]
    old = H.temps
    H.temps = lambda: pd.concat([old(), pd.read_csv(H.DATA / "nyc_2026.csv", na_values="M", parse_dates=["valid"]).dropna().assign(valid=lambda d: d.valid.astype("datetime64[ns]"))]).drop_duplicates("valid").sort_values("valid").reset_index(drop=True)
    n = H.load("now")
    n = n[n.rec < n.rec.max() - pd.Timedelta("7D")]
    a, w = n[(n.code == "NO HEAT") & n.fa.notna()], n[(n.code == "NO HOT WATER") & n.fa.notna()]
    R["9 this winter"] = {"from to": [str(n.rec.min())[:10], str(n.rec.max())[:10]], "heat": two(a), "hot water": two(w), "range of the ratio": H.boot(a, lambda d: d[d.fa < 45].viol.mean() / d[d.fa >= H.LINE].viol.mean(), 200),
                          "how they end": {k: g.why.value_counts(normalize=True).round(3).to_dict() for k, g in a.groupby(pd.cut(a.fa, [0, 45, 55, 100], right=False).astype(str))}}
    c = n[n.visit & n.day & n.tv.notna() & (n.code == "NO HEAT")]
    R["9 visits by outside temperature"] = c.groupby(pd.cut(c.tv, [0, 45, 50, 55, 57, 65, 100], right=False).astype(str)).agg(n=("viol", "size"), v=("viol", "mean"), nr=("notreq", "mean")).round(3).to_dict("index")
    for k, r in R.items():
        print(k, r)
    (H.OUT / "break.json").write_text(json.dumps(R, indent=1, default=float), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
