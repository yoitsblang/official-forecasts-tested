"""F364: attempts to break the exam result. python -m augur.septic_break"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from augur import septic as s

OUT = Path(__file__).resolve().parents[1] / "research/septic/break.json"; o = {}; T = {}
for part in ("practice", "exam"):
    a, b = s.load(part); T[part] = (a, b); r = o.setdefault(part, {}); y3 = 1095; f = a[a.d < ("2019-01-01" if part == "practice" else "2023-12-01")]
    old = a.septicsystemtype.isin(["Cesspool", "Seepage Pit"]); r["cesspools and pits: n, field bad"] = [int(old.sum()), round(float(a.field[old].mean()), 3)]
    r["without them, by age"] = {k: [len(h), round(float(h.field.mean()), 3)] for k, h in a[~old].groupby("band")}
    r["gravity systems only, by age"] = {k: [len(h), round(float(h.field.mean()), 3)] for k, h in a[a.septicsystemtype.eq("Gravity")].groupby("band")}
    r["by county and age"] = {c: {k: [len(h), round(float(h.field.mean()), 3)] for k, h in g.groupby("band")} for c, g in a.groupby("taxparcelcounty")}
    r["by year"] = {int(y): [len(h), round(float(h.field.mean()), 3), round(float((h.o == "Unsatisfactory").mean()), 3)] for y, h in a.groupby(a.d.dt.year)}
    l = a.groupby("licensenumber").field.agg(["size", "mean"]); l = l[l["size"] >= 200]; r["inspectors with 200 and more: number, lowest, middle, highest share of bad fields"] = [len(l)] + [round(float(x), 3) for x in (l["mean"].min(), l["mean"].median(), l["mean"].max())]
    e = a.assign(x=a.field - a.band.map(a.groupby("band").field.mean())); q = e.groupby("licensenumber").x.agg(["size", "mean"]); q = q[q["size"] >= 200]["mean"]; r["same, after the age of the system: lowest and highest against the average, points"] = [round(100 * float(q.min()), 1), round(100 * float(q.max()), 1)]
    w = a[a.m <= 4]; d = a[a.m.between(7, 11)]; c = pd.concat([w.groupby(["licensenumber", "band"]).field.agg(["sum", "size"]), d.groupby(["licensenumber", "band"]).field.agg(["sum", "size"])], axis=1, keys=["w", "d"]).dropna(); k = c[("w", "size")] * c[("d", "size")] / (c[("w", "size")] + c[("d", "size")])
    r["January-April minus July-November within inspector and age, points"] = round(100 * float((k * (c[("w", "sum")] / c[("w", "size")] - c[("d", "sum")] / c[("d", "size")])).sum() / k.sum()), 2)
    # homes with a permit that were not inspected in these years: replacements in three years, same ages
    nw = b[b.constructiontype.isin(["New Construction", "Replacement"])].groupby("pc").d.max; y0 = pd.Timestamp("2015-07-01" if part == "practice" else "2021-07-01"); past = b[(b.d < y0) & b.constructiontype.isin(["New Construction", "Replacement"])].groupby("pc").d.max(); past = past[~past.index.isin(a.pc)]
    fut = b[(b.d >= y0) & (b.d < y0 + pd.Timedelta(days=y3)) & b.constructiontype.eq("Replacement")].pc.unique(); band = pd.cut((y0 - past).dt.days / 365.25, s.AGES).astype(str); hit = pd.Series(past.index.isin(fut), index=past.index); r["not inspected, replaced within three years, by age"] = {k: [int(len(h)), round(float(h.mean()), 4)] for k, h in hit.groupby(band)}
    z = f[~(f.new < 90) & f.o.isin(["Satisfactory", "Concerns"])]; r["passed, replaced from day 90 to 3 years, by age"] = {k: {n: [len(h), round(float((h.new <= y3).mean()), 4)] for n, h in g.groupby("o")} for k, g in z.groupby("band")}
    x = z[(z.o == "Satisfactory")]; r["satisfactory, new system by days"] = {f"{u}-{v}": int(((x.new >= u) & (x.new < v)).sum()) for u, v in ((90, 365), (365, 730), (730, 1096))}
    u = f[f.field]; m = u.pc.isin(b[b.d < "2012-01-01"].pc); r["bad field, parcel had an older permit (so its number is known): n, replaced in 3 years, no permit of any kind"] = [int(m.sum()), round(float((u.new[m] <= y3).mean()), 3), round(float((~(u["any"][m] <= y3)).mean()), 3)]
    r["overall unsatisfactory but field fine: share, any permit in 3 years, new system in 3 years"] = [round(float(((f.o == "Unsatisfactory") & ~f.field).mean()), 3)] + [round(float((h <= y3).mean()), 3) for h in (f["any"][(f.o == "Unsatisfactory") & ~f.field], f.new[(f.o == "Unsatisfactory") & ~f.field])]
OUT.write_text(json.dumps(o, indent=1), encoding="utf-8"); print(json.dumps(o, indent=1))
# added after the exam was open (rule read December 27, 2026: cesspools and seepage pits must be replaced within one year, 7 DE Admin. Code 7101, 5.4.6.3.20)
q = {}
for part, (a, b) in T.items():
    f = a[a.d < ("2019-01-01" if part == "practice" else "2023-12-01")]; c = f[f.septicsystemtype.isin(["Cesspool", "Seepage Pit"]) | f.treatmenttanktype.eq("Cesspool")]
    q[part] = {"n": len(c), "replaced within one year, three years": [s.ci(c, lambda h: ((h.new <= k).sum(), len(h))) for k in (365, 1095)], "no permit of any kind in three years": s.ci(c, lambda h: ((~(h["any"] <= 1095)).sum(), len(h))), "by year, one year": {int(y): [len(h), round(float((h.new <= 365).mean()), 3)] for y, h in c.groupby(c.d.dt.year)},
               "overall result": c.o.value_counts(normalize=True).round(3).to_dict(), "inspected again later": int((c.pc.map(a.pc.value_counts()) > 1).sum())}
o["later addition: cesspools and pits"] = q; OUT.write_text(json.dumps(o, indent=1), encoding="utf-8"); print("CESS", json.dumps(q))
