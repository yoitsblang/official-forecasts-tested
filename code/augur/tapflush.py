"""F356: does a short flush of the tap get lead out or in? New York's free test kits (research/tapflush/PLAN.md).
python -m augur.tapflush get practice|exam ; practice"""
import io, json, sys, urllib.parse, urllib.request
from pathlib import Path
from .paths import DATA

import numpy as np
import pandas as pd

D, R = DATA / "tapflush", Path("research/tapflush"); UA = "ResearchClient/1.0"
SPAN = dict(practice="date_collected < '2023-01-01'", exam="date_collected >= '2023-01-01'"); RN = np.random.default_rng(7)


def get(k):
    if k != "practice": assert "## Claims for the exam" in (R / "PLAN.md").read_text(encoding="utf8"), "claims first"
    q = urllib.parse.urlencode({"$where": SPAN[k], "$limit": 100000, "$order": "kit_id"}); r = urllib.request.Request("https://data.cityofnewyork.us/resource/k5us-nav4.csv?" + q, headers={"User-Agent": UA})
    d = pd.read_csv(io.BytesIO(urllib.request.urlopen(r, timeout=300).read()), dtype=str); d.to_parquet(D / f"{k}.parquet"); print(k, len(d), d.date_collected.min(), d.date_collected.max())


def load(k):
    d = pd.read_parquet(D / f"{k}.parquet"); n0 = len(d); d = d.drop_duplicates("kit_id"); num = lambda c: pd.to_numeric(d[c].astype(str).str.replace("<", ""), errors="coerce")
    for a, b in (("p1", "lead_first_draw_mg_l"), ("p2", "lead_1_2_minute_flush_mg_l"), ("p5", "lead_5_minute_flush_mg_l")): d[a] = num(b) * 1000
    for a, b in (("c1", "copper_first_draw_mg_l"), ("c2", "copper_1_2_minute_flush_mg_l")): d[a] = num(b)
    d["y"] = d.date_collected.str[:4].astype(int); d["z"] = d.zipcode.astype(str).str[:5]; d = d[d.p1.notna() & d.p2.notna()].reset_index(drop=True); d["worse"] = d.p2 >= d.p1 + 1; d["better"] = d.p2 <= d.p1 - 1; d.attrs["n0"] = n0; return d


def ci(d, f, n=500):
    G = [g for _, g in d.groupby("z")]; v = [f(pd.concat([G[i] for i in RN.integers(0, len(G), len(G))])) for _ in range(n)]; return [round(float(x), 4) for x in np.percentile(v, [2.5, 97.5])]


def facts(d):
    o = dict(kits=len(d), any_lead=float(((d.p1 >= 1) | (d.p2 >= 1)).mean()), worse=float(d.worse.mean()), better=float(d.better.mean()), mean_first=float(d.p1.mean()), mean_flush=float(d.p2.mean()), median=[float(d.p1.median()), float(d.p2.median())])
    for t in (5, 10, 15): o[f"over{t}"] = dict(first=float((d.p1 >= t).mean()), flush=float((d.p2 >= t).mean()), only_flush=float(((d.p1 < t) & (d.p2 >= t)).mean()), only_first=float(((d.p1 >= t) & (d.p2 < t)).mean()), share_of_high_missed_by_first=float((d.p1[d.p2 >= t] < t).mean()))
    c = d[(d.c1 >= .02) & (d.c2 <= .8 * d.c1)]; o["copper fell"] = dict(kits=len(c), worse=float(c.worse.mean()), better=float(c.better.mean())); c = d[(d.c1 >= .02) & (d.c2 >= 1.2 * d.c1)]; o["copper rose"] = dict(kits=len(c), worse=float(c.worse.mean()), better=float(c.better.mean())); return o


def place(a, b, w=50):
    m = a.worse.mean(); g = a.groupby("z").worse.agg(["sum", "size"]); s = (g["sum"] + w * m) / (g["size"] + w); q = b.assign(s=b.z.map(s).fillna(m)); q = q.sort_values("s"); r = q.s.rank(pct=True, method="average"); top, low = q[r > .8], q[r <= .2]; f = lambda x: dict(kits=len(x), zips=int(x.z.nunique()), worse=float(x.worse.mean()), better=float(x.better.mean()), first=float(x.p1.mean()), flush=float(x.p2.mean()), flush5=float((x.p2 >= 5).mean()), calmed5=float(((x.p1 < 5) & (x.p2 >= 5)).mean()))
    return dict(top=f(top), low=f(low), all=f(q)), sorted(top.z.unique())


def exam(d, b):
    b = b.reset_index(drop=True); f = facts(b); P, z = place(d, b); C = []; add = lambda n, ok, **k: C.append(dict(claim=n, held=bool(ok), **{a: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for a, v in k.items()}))
    add(1, .05 <= f["worse"] <= .09, worse=f["worse"], ci=ci(b, lambda x: x.worse.mean())); add(2, f["better"] >= 2.5 * f["worse"], better=f["better"], times=f["better"] / f["worse"])
    m10, m15 = (f[f"over{t}"]["share_of_high_missed_by_first"] for t in (10, 15)); add(3, m10 >= .5 and m15 >= .6, at10=m10, at15=m15, n10=int((b.p2 >= 10).sum()), n15=int((b.p2 >= 15).sum()))
    q = b[b.p1 < .5]; add(4, (q.p2 >= 5).mean() <= .005, kits=len(q), ge5=(q.p2 >= 5).mean(), ge10=(q.p2 >= 10).mean()); q = b[(b.p1 >= 3) & (b.p1 < 5)]; add(5, (q.p2 >= 10).mean() >= .08, kits=len(q), ge5=(q.p2 >= 5).mean(), ge10=(q.p2 >= 10).mean(), ge15=(q.p2 >= 15).mean())
    add(6, f["copper fell"]["worse"] >= .8 * f["worse"], fell=f["copper fell"]["worse"], kits=f["copper fell"]["kits"]); t, l, a = P["top"]["worse"], P["low"]["worse"], P["all"]["worse"]; add(7, t >= 3 * l and t >= 1.5 * a, top=t, low=l, all=a)
    q = b[b.p5.notna() & (b.p2 >= 10)]; add(8, (q.p5 < 5).mean() >= .6, kits=len(q), under5=(q.p5 < 5).mean()); Z = pd.read_parquet(D / "zip_lines.parquet"); g = lambda x: x.groupby("z").worse.agg(["mean", "size"]); G = g(d).join(g(b), lsuffix="_a", rsuffix="_b").join(Z); G = G[(G.size_a >= 100) & (G.size_b >= 100)]
    h, m = G.mean_a.corr(G.mean_b, "spearman"), G.lead.corr(G.mean_b, "spearman"); add(9, h >= m + .1, zips=len(G), history=h, pipe_list=m); return dict(kits=len(b), claims=C, facts=f, place=P, years={int(y): dict(kits=len(g), worse=round(float(g.worse.mean()), 4), better=round(float(g.better.mean()), 4)) for y, g in b.groupby("y")})


if __name__ == "__main__":
    if sys.argv[1] == "exam":
        assert "## Claims for the exam" in (R / "PLAN.md").read_text(encoding="utf8") and not (R / "exam.json").exists(), "claims first, and only once"
        O = exam(load("practice"), load("exam")); (R / "exam.json").write_text(json.dumps(O, indent=1, default=float)); print(O["kits"], sum(c["held"] for c in O["claims"]), "of", len(O["claims"])); [print(c) for c in O["claims"]]; print(O["years"]); print(O["facts"])
    if sys.argv[1] == "get": get(sys.argv[2])
    if sys.argv[1] == "practice":
        d = load("practice"); O = dict(rows=d.attrs["n0"], facts=facts(d), years={int(y): dict(kits=len(g), worse=float(g.worse.mean()), better=float(g.better.mean())) for y, g in d.groupby("y")}, boro={b: dict(kits=len(g), worse=float(g.worse.mean()), better=float(g.better.mean())) for b, g in d.groupby("borough") if len(g) > 200})
        O["worse_ci"] = ci(d, lambda x: x.worse.mean()); t = d[d.p5.notna()]; O["three"] = dict(kits=len(t), first=float(t.p1.mean()), flush=float(t.p2.mean()), five=float(t.p5.mean()), when_worse=dict(kits=int(t.worse.sum()), first=float(t.p1[t.worse].mean()), flush=float(t.p2[t.worse].mean()), five=float(t.p5[t.worse].mean()), five_ge5=float((t.p5[t.worse] >= 5).mean()), flush_ge5=float((t.p2[t.worse] >= 5).mean())) if t.worse.any() else {})
        O["place"], z = place(d[d.y <= 2019], d[d.y >= 2020]); O["zips"] = z; rnd = lambda x: {k: rnd(v) for k, v in x.items()} if isinstance(x, dict) else [rnd(v) for v in x] if isinstance(x, list) else round(x, 4) if isinstance(x, float) else x; O = rnd(O); (R / "practice.json").write_text(json.dumps(O, indent=1)); [print(k, json.dumps(v)) for k, v in O.items()]
