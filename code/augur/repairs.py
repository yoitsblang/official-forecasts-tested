"""F341: a repair in New York, does it hold?   python -m augur.repairs get c 2021-10 2026-12 | get v 2021-01 2026-12
Source: NYC Open Data, Housing Preservation and Development, complaints (ygpa-z7cr) and violations (wvxf-dwi5)."""
import json, subprocess, sys, time, urllib.parse
from pathlib import Path
from .paths import DATA

import numpy as np
import pandas as pd

D = DATA / "repairs"; RAW = D / "raw"; UA = "augur-research/0.5 (public research)"
C = dict(c=("ygpa-z7cr", "received_date", "problem_id,complaint_id,received_date,building_id,borough,apartment,unit_type,space_type,type,major_category,minor_category,problem_code,problem_status,problem_status_date,status_description,problem_duplicate_flag,complaint_anonymous_flag"),
         v=("wvxf-dwi5", "inspectiondate", "violationid,buildingid,boro,apartment,class,inspectiondate,originalcertifybydate,originalcorrectbydate,newcorrectbydate,certifieddate,ordernumber,novissueddate,currentstatus,currentstatusdate,novtype,violationstatus"))


def get(kind, a, b):
    """One file per month, packed on the way; a finished month is not fetched again."""
    i, d, cols = C[kind]; RAW.mkdir(parents=True, exist_ok=True)
    for m in pd.period_range(a, b, freq="M"):
        f = RAW / f"{kind}_{m}.csv.gz"
        if f.exists(): continue
        q = urllib.parse.urlencode({"$select": cols, "$where": f"{d} >= '{m}-01' and {d} < '{m + 1}-01'", "$limit": 5000000}, safe="$,:"); t = f.with_suffix(".part")
        for k in range(4):
            r = subprocess.run(["curl", "-sS", "--fail", "-A", UA, "-H", "Accept-Encoding: gzip", "--max-time", "900", "-o", str(t), f"https://data.cityofnewyork.us/resource/{i}.csv?{q}"], capture_output=True, text=True)
            if r.returncode == 0: break
            print(m, r.stderr.strip()[:200], flush=True); time.sleep(20 * (k + 1))
        else: raise SystemExit(f"{m}: no answer")
        t.rename(f); print(kind, m, round(f.stat().st_size / 1e6, 1), "MB", flush=True)


RULE = [("violation", r"[Vv]iolations were issued|a violation was issued|Section 8 Failure"), ("violation before", r"previously issued"), ("said fixed", r"verified that the following conditions were corrected|had been restored|condition was corrected"),
        ("no access", r"not able to gain access|unable to access the rooms|unable to complete the inspection|unable to gain access|did not have enough time"), ("heat not required", r"[Hh]eat was not required"), ("no violation", r"No violations were issued|did not violate")]


def reason(x):
    """Closing reason, read from the city's sentence. "No violations were issued" must not count as a violation."""
    u = pd.Series(x.unique()); y = u.fillna("").str.replace("No violations were issued", "NOVIO"); o = pd.Series("other", u.index)
    for n, r in reversed(RULE): o[y.str.contains(r.replace("No violations were issued", "NOVIO"), regex=True)] = n
    o[y.str.contains("still open")] = "open"; return x.map(dict(zip(u, o)))


def load():
    """Complaints: one row per trouble. unit = the building for building-wide troubles, else the flat; the trouble is the city's minor category (heat: building-wide or flat)."""
    O = []
    for f in sorted(RAW.glob("c_*.csv.gz")):
        t = pd.read_csv(f, dtype=str); d = lambda c: pd.to_datetime(t[c].str[:19], format="%Y-%m-%dT%H:%M:%S", errors="coerce"); w = t.unit_type != "APARTMENT"
        O.append(pd.DataFrame({"id": t.problem_id.astype("int64"), "b": pd.to_numeric(t.building_id, errors="coerce").fillna(0).astype("int32"), "boro": t.borough, "apt": np.where(w, "BLDG", t.apartment.fillna("?").str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)), "wide": w, "cat": t.major_category, "minor": t.minor_category, "code": t.problem_code, "type": t.type, "rec": d("received_date"), "end": d("problem_status_date"), "open": t.problem_status != "CLOSE", "why": reason(t.status_description), "dup": t.problem_duplicate_flag == "Y", "anon": t.complaint_anonymous_flag == "Y"}))
    t = pd.concat(O, ignore_index=True).drop_duplicates("id"); t = t[t.b > 0]
    for c in ("boro", "apt", "cat", "minor", "code", "type", "why"): t[c] = t[c].astype("category")
    t.sort_values("rec").to_parquet(D / "c.parquet"); return t


def viol():
    """Violations: one row each. code = the order number (the kind of defect)."""
    O = []
    for f in sorted(RAW.glob("v_*.csv.gz")):
        t = pd.read_csv(f, dtype=str); d = lambda c: pd.to_datetime(t[c].str[:10], format="%Y-%m-%d", errors="coerce"); O.append(pd.DataFrame({"id": t.violationid.astype("int64"), "b": pd.to_numeric(t.buildingid, errors="coerce").fillna(0).astype("int32"), "apt": t.apartment.fillna("BLDG").str.upper().str.replace(r"[^A-Z0-9]", "", regex=True), "cl": t["class"], "code": t.ordernumber, "seen": d("inspectiondate"), "due": d("newcorrectbydate").fillna(d("originalcorrectbydate")), "certby": d("originalcertifybydate"), "cert": d("certifieddate"), "status": t.currentstatus, "sdate": d("currentstatusdate"), "open": t.violationstatus != "Close"}))
    t = pd.concat(O, ignore_index=True).drop_duplicates("id"); t = t[t.b > 0]
    for c in ("apt", "cl", "code", "status"): t[c] = t[c].astype("category")
    t.sort_values("seen").to_parquet(D / "v.parquet"); return t


def follow(key, start, rec, own=None):
    """Days from start (seconds) to the first later report with the same key. rec: all reports (key, time)."""
    k, r = rec; o = np.lexsort((r, k)); k, r = k[o], r[o]; big = 10 ** 11; z = k.astype("int64") * big + r; i = np.searchsorted(z, key.astype("int64") * big + start, "right"); ok = i < len(z); n = np.full(len(key), np.inf); j = i[ok]; same = k[j] == key[ok]; v = np.where(same, (r[j] - start[ok]) / 86400, np.inf); n[ok] = v; return n


LAG = (1, 7, 14, 30, 90, 365); WHY = ("said fixed", "violation", "no violation", "no access")


def closed(a, b, wide=False):
    """All closings between a and b (dates) of first reports, with the days to the next report of the same trouble. wide: heat counted for the whole building, whoever reports."""
    t = pd.read_parquet(D / "c.parquet"); end = t.rec.max().normalize(); heat = (t.cat == "HEAT/HOT WATER").values; m = t.minor.astype(str).where(~heat, "HEAT") if wide else t.minor.astype(str); u = np.where(heat, "BLDG", t.apt.astype(str)) if wide else t.apt.astype(str)
    k = pd.factorize(t.b.astype(str) + "|" + u + "|" + m)[0]; T0 = pd.Timestamp("2020-01-01"); sec = lambda x: ((x - T0).dt.total_seconds()).fillna(0).astype("int64").values; r = sec(t.rec); e = sec(t.end); n = follow(k, e, (k, r)); t["key"], t["next"], t["days"] = k, n, (e - r) / 86400
    g = pd.Series(r).groupby(k).cumcount().values; t["before"] = g; ok = (~t.open & ~t.dup & (t.end >= a) & (t.end < b) & (t.days >= 0)).values; t["left"] = (end - t.end).dt.days; return t[ok]


def table(x, by, least=300):
    """Share reported again within so many days, only closings that could be followed that long."""
    O = {}
    for g, v in x.groupby(by, observed=True):
        if len(v) >= least: O[" | ".join(map(str, g)) if isinstance(g, tuple) else str(g)] = dict(n=len(v), **{str(l): round(float((v.next[v.left >= l] <= l).mean()), 4) if (v.left >= l).sum() >= least else None for l in LAG})
    return O


T0 = pd.Timestamp("2020-01-01"); DAY = 86400; Z = 10 ** 11


def sec(x): return ((x - T0).dt.total_seconds()).fillna(0).astype("int64").values


def heat(a, b):
    """Closings of heat and hot water troubles, repeats counted for the whole building, with what was known at the closing: earlier reports of the building."""
    x = closed(a, b, True); h = x[(x.cat == "HEAT/HOT WATER") & (x.left >= 30)].copy(); t = pd.read_parquet(D / "c.parquet", columns=["b", "cat", "rec", "apt"]); c = t[t.cat == "HEAT/HOT WATER"]; count = lambda q: (lambda z: lambda bb, i, j: np.searchsorted(z, bb * Z + j, "left") - np.searchsorted(z, bb * Z + i, "left"))(np.sort(q.b.values.astype("int64") * Z + sec(q.rec)))
    H, E = count(c), count(t[t.cat != "HEAT/HOT WATER"]); B = h.b.values.astype("int64"); r, e = sec(h.rec), sec(h.end)
    h["past"] = H(B, r - 365 * DAY, r - 14 * DAY)      # reports in the year before, the last two weeks left out
    for n, i, j in (("h90", 90, 14), ("h14", 14, 7), ("h7", 7, 0), ("h1", 1, 0)): h[n] = H(B, r - i * DAY, r - j * DAY)
    h["since"] = H(B, r + 1, e); h["others"] = E(B, r - 365 * DAY, r); h["month"] = h.end.dt.month; h["hour"] = h.end.dt.hour
    for i in (0, 7, 14, 21, 28): h[f"a{i}"] = H(B, e + i * DAY, e + (i + 7) * DAY) > 0
    for i in (7, 14, 21, 28): h[f"b{i}"] = H(B, r - i * DAY, r - (i - 7) * DAY) > 0
    h["y"] = h.next <= 30; return h


PAST = [-1, 0, 3, 30, 10 ** 6]; PN = ["none", "1 to 3", "4 to 30", "more than 30"]


def facts(h):
    """Questions A, B and D for heat."""
    f = h[h.wide & (h.why == "said fixed")]; O = dict(n=len(f), again={str(l): round(float((f.next <= l).mean()), 4) for l in (1, 7, 14, 30)}, week_after=round(float(f.a0.mean()), 4), week_before=round(float(f.b7.mean()), 4), before=[round(float(f[f"b{i}"].mean()), 4) for i in (28, 21, 14, 7)], after=[round(float(f[f"a{i}"].mean()), 4) for i in (0, 7, 14, 21, 28)])
    O["by_past"] = {k: [len(v), round(float((v.next <= 14).mean()), 4), round(float(v.y.mean()), 4)] for k, v in f.groupby(pd.cut(f.past, PAST, labels=PN), observed=True)}; s = f.sort_values("end").assign(season=lambda d: (d.end + pd.Timedelta(days=100)).dt.year).drop_duplicates(["b", "season"]); O["first of a building in a season"] = [len(s), round(float(s.y.mean()), 4)]
    w = h[h.wide & h.end.dt.month.isin([12, 1, 2])]; O["winter, by reason and past"] = {k: {p: [len(q), round(float(q.y.mean()), 4)] for p, q in v.groupby(pd.cut(v.past, PAST, labels=PN), observed=True)} for k, v in w[w.why.isin(WHY)].groupby("why", observed=True)}
    g = f.groupby("b").size().sort_values(ascending=False); O["share of closings in the top tenth of buildings"] = round(float(g.head(len(g) // 10).sum() / g.sum()), 4); return O


def certified(a, b):
    """Question C: class B and C violations; the same order number written again for the same flat (or the building's common parts)."""
    v = pd.read_parquet(D / "v.parquet"); end = v.seen.max(); v["k"] = pd.factorize(v.b.astype(str) + "|" + v.apt.astype(str) + "|" + v.code.astype(str))[0]; rec = (v.k.values, sec(v.seen)); w = v[v.cl.isin(["B", "C"])]; O = {}
    for n, x, d in (("certified", w[w.cert.notna() & (w.cert >= w.seen)], "cert"), ("not certified", w[w.cert.isna()], "due")):
        x = x[(x[d] >= a) & (x[d] < b) & (x[d] <= end - pd.Timedelta(days=365))]; nx = follow(x.k.values, sec(x[d]) + DAY - 1, rec); y = nx <= 365; fl = (x.apt != "BLDG").values
        O[n] = dict(n=len(x), **{str(l): round(float((nx <= l).mean()), 4) for l in (30, 90, 365)}, flat=round(float(y[fl].mean()), 4), building=round(float(y[~fl].mean()), 4), by_code={str(k): [int(m), round(float(q), 4)] for k, m, q in pd.DataFrame({"c": x.code.values, "y": y}).groupby("c", observed=True).y.agg(["size", "mean"]).reset_index().values if m >= 3000})
        if n == "certified": O[n]["status"] = x.status.value_counts().head(12).to_dict()
    return O


X = ["past", "h90", "h14", "h7", "h1", "since", "others", "month", "hour", "days", "wide", "boro", "why", "anon"]


def forecast(tr, te):
    """Question E: heat reported again in the building within 30 days. Rulers: rate by reason and month; rate by the building's reports in the year before."""
    import lightgbm as lgb
    p = lambda k: pd.Series(k(tr)).to_frame("k").assign(y=tr.y.values).groupby("k").y.mean(); ka = lambda d: d.why.astype(str).values + d.wide.astype(str).values + d.month.astype(str).values; kb = lambda d: np.searchsorted([0, 1, 2, 4, 7, 11, 21, 31, 61, 121], d.past.values, "right"); m = lgb.train({"objective": "binary", "learning_rate": .05, "num_leaves": 31, "min_data_in_leaf": 200, "num_threads": 2, "verbose": -1, "seed": 1}, lgb.Dataset(tr[X], tr.y), 250)
    P = {"reason and month": pd.Series(ka(te)).map(p(ka)).fillna(tr.y.mean()).values, "year before": pd.Series(kb(te)).map(p(kb)).values, "ours": m.predict(te[X])}; y = te.y.values.astype(float); E = {k: (v - y) ** 2 for k, v in P.items()}; r = np.random.default_rng(1); u, i = np.unique(te.b.values, return_inverse=True); W = r.poisson(1, (400, len(u))); S = {k: np.bincount(i, v) for k, v in E.items()}
    auc = lambda q: (lambda k: (k[y == 1].mean() - (y.sum() + 1) / 2) / (len(y) - y.sum()))(pd.Series(q).rank().values); c = pd.cut(P["ours"], np.arange(0, 1.01, .1)); return dict(n=len(y), rate=round(float(y.mean()), 4), brier={k: round(float(v.mean()), 4) for k, v in E.items()}, order={k: round(float(auc(v)), 3) for k, v in P.items()}, **{"gain against " + k: [round(100 * float(1 - S["ours"].sum() / S[k].sum()), 1), *(round(100 * float(q), 1) for q in np.percentile(1 - (W @ S["ours"]) / (W @ S[k]), [2.5, 97.5]))] for k in ("reason and month", "year before")}, honest=[[round(float(a), 3), round(float(b), 3), int(n)] for a, b, n in zip(pd.Series(P["ours"]).groupby(c, observed=False).mean(), pd.Series(y).groupby(c, observed=False).mean(), pd.Series(y).groupby(c, observed=False).size())], top=dict(sorted(zip(X, m.feature_importance("gain").round().tolist()), key=lambda q: -q[1])[:6]))


def other(a, b):
    """Question A for the troubles inside flats, by trouble and reason, and question F."""
    x = closed(a, b); o = x[(x.cat != "HEAT/HOT WATER") & ~x.wide]; O = {"all": table(o[o.why.isin(WHY)], "why"), "trouble": table(o, "minor", 3000), "both": table(o[o.why.isin(WHY)], ["minor", "why"], 2000)}
    q = lambda v: [len(v), *(round(float(z), 1) for z in np.percentile(v.days, [25, 50, 75, 90]))]; O["days to close"] = {"heat": q(x[x.cat == "HEAT/HOT WATER"]), **{str(k): q(v) for k, v in o.groupby("cat", observed=True) if len(v) >= 3000}}; return O


def practice():
    h = heat("2022-10-01", "2024-01-01"); o = dict(heat=facts(h), certified=certified("2022-01-01", "2024-01-01"), forecast=forecast(h[h.end < "2023-08-01"], h[h.end >= "2023-08-01"]), other=other("2022-01-01", "2024-01-01")); Path("research/repairs/practice.json").write_text(json.dumps(o, indent=1), encoding="utf8"); return o


def show(o):
    [print(k, v) for k, v in o["heat"].items()]; [print(k, {a: b for a, b in v.items() if a != "by_code"}) for k, v in o["certified"].items()]; print(o["forecast"]); print(o["other"]["all"]); print(o["other"]["days to close"])


YEARS = {"2024": ("2024-01-01", "2025-01-01"), "2025": ("2025-01-01", "2026-01-01"), "2026": ("2026-01-01", "2026-10-01")}


def exam():
    """Once."""
    tr = heat("2022-10-01", "2024-01-01"); h = heat("2024-01-01", "2026-10-01"); P = {y: h[(h.end >= a) & (h.end < b)] for y, (a, b) in YEARS.items()}; o = dict(heat={**{y: facts(v) for y, v in P.items()}, "all": facts(h)}, forecast={**{y: forecast(tr, v) for y, v in P.items()}, "all": forecast(tr, h)}, certified={**{y: certified(*YEARS[y]) for y in ("2024", "2025")}, "all": certified("2024-01-01", "2026-01-01")}, other={**{y: other(*YEARS[y]) for y in ("2024", "2025")}, "all": other("2024-01-01", "2026-10-01")})
    H, F, V, O = o["heat"], o["forecast"], o["certified"], o["other"]; ev = lambda g, D, ys=("2024", "2025", "2026"): all(g(D[y]) for y in ys); two = ("2024", "2025"); w = H["all"]["winter, by reason and past"]; bc = V["all"]["certified"]["by_code"]; C = {}
    C[1] = ev(lambda x: .47 <= x["again"]["14"] <= .62 and .59 <= x["again"]["30"] <= .74, H); C[2] = ev(lambda x: x["week_after"] >= x["week_before"], H); C[3] = ev(lambda x: .18 <= x["by_past"]["none"][2] <= .34 and x["by_past"]["more than 30"][2] >= .85, H)
    C[4] = all(abs(w["said fixed"][k][1] - w["no access"][k][1]) <= .06 for k in PN) and w["violation"]["none"][1] - w["said fixed"]["none"][1] >= .10; C[5] = ev(lambda x: .15 <= x["certified"]["flat"] <= .26 and .19 <= x["not certified"]["flat"] <= .31, V, two); C[6] = .24 <= bc["569"][1] <= .40 and .24 <= bc["568"][1] <= .40 and .12 <= bc["550"][1] <= .24
    C[7] = ev(lambda x: .22 <= x["all"]["no violation"]["365"] <= .33 and x["all"]["said fixed"]["365"] <= .20, O, two); C[8] = ev(lambda x: x["gain against reason and month"][0] >= 20 and x["gain against year before"][0] >= 7 and x["order"]["ours"] >= .78, F); C[9] = all(abs(a - b) <= .06 for a, b, n in F["all"]["honest"] if n >= 1000); C[10] = ev(lambda x: .38 <= x["share of closings in the top tenth of buildings"] <= .54, H)
    q = O["all"]["days to close"]; C[11] = 1.5 <= q["heat"][2] <= 3 and all(5 <= v[2] <= 21 for k, v in q.items() if k != "heat"); o["claims"] = {k: bool(v) for k, v in C.items()}; Path("research/repairs/exam.json").write_text(json.dumps(o, indent=1), encoding="utf8"); return o


if __name__ == "__main__":
    if sys.argv[1] == "get": get(*sys.argv[2:5])
    if sys.argv[1] == "load": t = load(); print(len(t), t.rec.min(), t.rec.max()); print(pd.crosstab(t.why, [t.rec.dt.year]).to_string()); print(pd.crosstab(t.why, t.dup).to_string())
    if sys.argv[1] == "viol": t = viol(); print(len(t)); print(pd.crosstab(t.status, t.cert.notna()).to_string())
    if sys.argv[1] == "practice": show(practice())
    if sys.argv[1] == "exam":
        o = exam(); print(o["claims"])
        for y in ("2024", "2025", "2026", "all"): print("==", y); show({"heat": {k: v for k, v in o["heat"][y].items()}, "certified": o["certified"].get(y, {}), "forecast": o["forecast"][y], "other": o["other"].get(y, o["other"]["all"])})
