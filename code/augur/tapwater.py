"""Which community water systems will break a health limit next year? EPA's own score against the whole record.
   python -m augur.tapwater table | explore | exam      Only what had been reported by the day of the forecast is used."""
import sys, json
import numpy as np, pandas as pd
from pathlib import Path
from .paths import DATA
D = DATA / "water"; OUT = Path("research/tapwater"); day = lambda s: pd.to_datetime(s, format="%m/%d/%Y", errors="coerce")
GROUP = {"110": "germs", "111": "germs", "121": "surface", "122": "surface", "123": "surface", "140": "ground", "210": "byproducts", "220": "byproducts", "310": "chemicals", "320": "chemicals", "331": "nitrate", "332": "arsenic", "333": "chemicals", "340": "radioactive", "350": "lead", "351": "lead"}


def table():
    """one row per violation of a community system, with the first formal action; no contact details are ever read"""
    p = pd.read_parquet(D / "pws.parquet"); p = p[p.PWS_TYPE_CODE == "CWS"]; import pyarrow.parquet as pq, pyarrow.compute as pc, pyarrow as pa; keep = pa.array(p.PWSID.unique()); f = pq.ParquetFile(D / "viol.parquet"); L = []; F = []
    for b in f.iter_batches(1 << 20, columns=["PWSID", "VIOLATION_ID", "COMPL_PER_BEGIN_DATE", "NON_COMPL_PER_BEGIN_DATE", "VIOLATION_CODE", "VIOLATION_CATEGORY_CODE", "IS_HEALTH_BASED_IND", "CONTAMINANT_CODE", "IS_MAJOR_VIOL_IND", "CALCULATED_RTC_DATE", "PUBLIC_NOTIFICATION_TIER", "RULE_CODE", "VIOL_FIRST_REPORTED_DATE", "ENFORCEMENT_DATE", "ENF_ACTION_CATEGORY", "ENF_FIRST_REPORTED_DATE"]):
        b = b.filter(pc.is_in(b["PWSID"], keep)).to_pandas(); F.append(b.loc[b.ENF_ACTION_CATEGORY.isin(["Formal", "Resolving"]), ["PWSID", "VIOLATION_ID", "ENF_ACTION_CATEGORY", "ENF_FIRST_REPORTED_DATE"]]); L.append(b.drop(columns=["ENFORCEMENT_DATE", "ENF_ACTION_CATEGORY", "ENF_FIRST_REPORTED_DATE"]).drop_duplicates(["PWSID", "VIOLATION_ID"]))
    v = pd.concat(L).drop_duplicates(["PWSID", "VIOLATION_ID"]); e = pd.concat(F); e["d"] = day(e.ENF_FIRST_REPORTED_DATE)      # the day EPA was told, not the day it is dated
    for k, c in (("Formal", "formal"), ("Resolving", "fixed")): v = v.merge(e[e.ENF_ACTION_CATEGORY == k].groupby(["PWSID", "VIOLATION_ID"]).d.min().rename(c).reset_index(), how="left", on=["PWSID", "VIOLATION_ID"])
    v["begin"] = day(v.NON_COMPL_PER_BEGIN_DATE).fillna(day(v.COMPL_PER_BEGIN_DATE)); v["rep"] = day(v.VIOL_FIRST_REPORTED_DATE); v["rtc"] = day(v.CALCULATED_RTC_DATE); v["health"] = v.IS_HEALTH_BASED_IND.eq("Y") & ~(v.RULE_CODE.eq("351") & v.VIOLATION_CODE.eq("2E")); v["tier"] = pd.to_numeric(v.PUBLIC_NOTIFICATION_TIER, errors="coerce"); v["group"] = v.RULE_CODE.map(GROUP).fillna("paper"); v["major"] = v.IS_MAJOR_VIOL_IND.eq("Y")
    tcr = v.RULE_CODE.isin(["110", "111"]) & v.VIOLATION_CODE.isin(["25", "26", "3B"]); nit = v.RULE_CODE.eq("331") & ~v.health & v.VIOLATION_CATEGORY_CODE.isin(["MR", "MON"]); v["points"] = np.where(v.health & v.tier.eq(1), 10, np.where(v.health | tcr | nit, 5, 1)); v["test"] = v.VIOLATION_CATEGORY_CODE.isin(["MR", "MON"]) & ~v.health; v["acute"] = v.health & v.tier.eq(1)
    v[["PWSID", "begin", "rep", "rtc", "fixed", "formal", "health", "acute", "test", "major", "group", "points"]].to_parquet(D / "v.parquet"); print(len(v), "violations,", int(v.health.sum()), "health,", int(v.formal.notna().sum()), "with a formal action;", v.points.value_counts().to_dict())
    p = p.assign(pop=pd.to_numeric(p.POPULATION_SERVED_COUNT), conn=pd.to_numeric(p.SERVICE_CONNECTIONS_COUNT), first=day(p.FIRST_REPORTED_DATE), off=day(p.PWS_DEACTIVATION_DATE), active=p.PWS_ACTIVITY_CODE.eq("A")); g = pd.read_parquet(D / "geo.parquet"); g = g[g.COUNTY_SERVED.notna()].drop_duplicates("PWSID"); p = p.merge(g[["PWSID", "COUNTY_SERVED"]], how="left", on="PWSID"); p[["PWSID", "PWS_NAME", "PRIMACY_AGENCY_CODE", "GW_SW_CODE", "OWNER_TYPE_CODE", "PRIMARY_SOURCE_CODE", "IS_WHOLESALER_IND", "pop", "conn", "first", "off", "active", "CITY_NAME", "COUNTY_SERVED"]].to_parquet(D / "p.parquet"); print(len(p), "systems, active", int(p.active.sum()))
    s = pd.read_parquet(D / "visits.parquet"); s = s[s.PWSID.isin(set(p.PWSID))]; E = [c for c in s if c.endswith("EVAL_CODE")]; s["bad"] = (s[E] == "S").sum(axis=1); s["minor"] = (s[E] == "M").sum(axis=1); s["when"] = day(s.VISIT_DATE); s["rep"] = day(s.FIRST_REPORTED_DATE); s["survey"] = s.VISIT_REASON_CODE.isin(["SNSV", "SNSP"]); s[["PWSID", "when", "rep", "bad", "minor", "survey"]].to_parquet(D / "s.parquet"); print(len(s), "visits", s.VISIT_REASON_CODE.value_counts().head(5).to_dict(), "with a significant deficiency", round(float((s.bad > 0).mean()), 3))


_c = {}
def data(k): _c.setdefault(k, pd.read_parquet(D / f"{k}.parquet")); return _c[k]


def panel(R, start=None, months=12):
    """all community systems active on day R, what the federal file held then, and who broke a health limit in the 12 months after the day `start`"""
    T = pd.Timestamp(R); start = pd.Timestamp(start or R); p = data("p"); p = p[((p["first"] <= T) | p["first"].isna()) & (p.active | (p.off > T))].drop_duplicates("PWSID").set_index("PWSID"); v = data("v"); k = v[(v.rep <= T) & (v.begin <= T) & v.PWSID.isin(p.index)]; f = pd.DataFrame(index=p.index); n = lambda m: m.groupby("PWSID").size().reindex(f.index).fillna(0).astype("float32"); ago = (T - k.begin).dt.days / 365.25
    h = k[k.health]; ha = ago[k.health]; t = k[k.test]; ta = ago[k.test]; o = k[~k.health & ~k.test]; oa = ago[~k.health & ~k.test]
    for a, x, z in (("h", h, ha), ("t", t, ta), ("o", o, oa)):
        for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 5), (5, 10), (10, 99)): f[f"{a}{lo}_{hi}"] = n(x[(z > lo if lo else z >= 0) & (z <= hi)])
        f[f"{a}_last"] = z.groupby(x.PWSID).min().reindex(f.index).fillna(60).astype("float32")
    f["h_quarters"] = h.assign(q=h.begin.dt.year * 4 + h.begin.dt.quarter)[ha <= 5].groupby("PWSID").q.nunique().reindex(f.index).fillna(0); f["major3"] = n(t[t.major & (ta <= 3)]); f["acute5"] = n(h[h.acute & (ha <= 5)])
    for g in ("germs", "surface", "ground", "byproducts", "nitrate", "arsenic", "radioactive", "lead", "chemicals"): f["h_" + g] = n(h[(h.group == g) & (ha <= 3)]); f["t_" + g] = n(t[(t.group == g) & (ta <= 3)])
    open_ = k[~(k.fixed <= T) & ~(k.formal <= T) & (ago <= 5)]; f["score"] = open_.groupby("PWSID").points.sum().reindex(f.index).fillna(0) + np.floor(((T - open_.groupby("PWSID").begin.min()).dt.days / 365.25).clip(0, 5)).reindex(f.index).fillna(0); f["open_h"] = n(open_[open_.health]); f["fixed1"] = n(h[(ha <= 1) & (h.fixed <= T)]); f["order1"] = n(h[(ha <= 1) & (h.formal <= T)]); f["order_open"] = n(h[(ha <= 5) & (h.formal <= T) & ~(h.fixed <= T)]); f["open_any"] = n(open_); f["formal5"] = n(k[(k.formal <= T) & (k.formal > T - pd.Timedelta(days=1826))])
    s = data("s"); s = s[(s.rep <= T) & (s["when"] <= T) & s.PWSID.isin(p.index)]; sa = (T - s["when"]).dt.days / 365.25; f["bad5"] = s[sa <= 5].groupby("PWSID").bad.sum().reindex(f.index).fillna(0); f["minor5"] = s[sa <= 5].groupby("PWSID").minor.sum().reindex(f.index).fillna(0); f["visits3"] = n(s[sa <= 3]); f["survey_age"] = sa[s.survey].groupby(s.PWSID).min().reindex(f.index).fillna(30)
    f["pop"] = np.log10(p["pop"].clip(1)).astype("float32"); f["conn"] = np.log10(p.conn.clip(1)).astype("float32"); f["age"] = ((T - p["first"]).dt.days / 365.25).astype("float32")
    for c in ("GW_SW_CODE", "OWNER_TYPE_CODE", "PRIMARY_SOURCE_CODE"): f[c] = p[c].astype("category").cat.set_categories(sorted(data("p")[c].dropna().unique())).cat.codes
    f["wholesale"] = p.IS_WHOLESALER_IND.eq("Y"); f["buys"] = p.PRIMARY_SOURCE_CODE.isin(["GWP", "SWP", "GUP"]); f["state"] = p.PRIMACY_AGENCY_CODE.values; f["county"] = (p.PRIMACY_AGENCY_CODE + "|" + p.COUNTY_SERVED.fillna("")).values
    hit = ((f.h0_1 + f.h1_2) > 0).astype(float); hit3 = ((f.h0_1 + f.h1_2 + f.h2_3) > 0).astype(float)
    for c, m in (("state", 30), ("county", 5)): a = hit.groupby(f[c]).transform("sum") - hit; b = f.groupby(c)["pop"].transform("size") - 1; f[c + "_rate"] = ((a + m * hit.mean()) / (b + m)).astype("float32")
    for g in ("byproducts", "nitrate", "arsenic", "radioactive"): w = (f["h_" + g] > 0).astype(float); f["near_" + g] = ((w.groupby(f.county).transform("sum") - w) / (f.groupby("county")["pop"].transform("size") - 1).clip(1)).astype("float32")
    N = v[v.health & (v.begin > start) & (v.begin <= start + pd.DateOffset(months=months))]; f["y"] = f.index.isin(set(N.PWSID)); f["y_acute"] = f.index.isin(set(N[N.acute].PWSID)); f["clean3"] = hit3 == 0; f["people"] = p["pop"].astype(float); f["year"] = start.year; return f


# EPA's own full download files as the Internet Archive kept them: day of the copy -> last day the federal water data in it can cover
COPIES = {"20180104004707": "2017-09-30", "20190525002716": "2019-03-31", "20201016211529": "2020-06-30", "20211102031052": "2021-09-30", "20230119034100": "2022-09-30", "20240611050902": "2024-03-31", "20250623054817": "2025-03-31"}


def official(stamp):
    """the systems EPA itself flagged as enforcement priority (serious violator) in that copy"""
    g = D / f"flag_{stamp}.parquet"
    if not g.exists():
        import zipfile
        z = zipfile.ZipFile(D / "echo" / f"{stamp}.zip"); n = max(z.infolist(), key=lambda i: i.file_size); h = pd.read_csv(z.open(n), nrows=0, encoding="latin1").columns; use = [c for c in h if c in ("SDWA_IDS", "SDWA_SNC_FLAG", "SDWA_CURR_SNC_FLAG", "SDWA_COMPLIANCE_STATUS", "SDWA_CURR_COMPLIANCE_STATUS")]; L = [c[c.SDWA_IDS.notna()] for c in pd.read_csv(z.open(n), usecols=use, dtype=str, encoding="latin1", chunksize=200000)]
        d = pd.concat(L).rename(columns=lambda c: c.replace("_CURR", "")); d["PWSID"] = d.SDWA_IDS.str.split(r"[ ,;|]+", regex=True); d["n"] = d.PWSID.str.len(); d.explode("PWSID").to_parquet(g)
    d = pd.read_parquet(g); d["on"] = d.SDWA_COMPLIANCE_STATUS.isin(["Serious Violator", "Enforcement Priority"]); return d      # the flag column itself is empty in some copies, the status is not


def cols(f): return [c for c in f if c not in ("y", "y_acute", "clean3", "people", "year", "state", "county")]


def fit(P, threads=3, rounds=350):
    import lightgbm as lgb
    X = pd.concat(P); c = cols(X); return lgb.train(dict(objective="binary", learning_rate=.04, num_leaves=31, min_data_in_leaf=200, feature_fraction=.5, bagging_fraction=.7, bagging_freq=1, lambda_l2=20, num_threads=threads, seed=1, verbose=-1), lgb.Dataset(X[c].astype("float32"), X.y.astype(int)), rounds), c


def caught(s, y, n):
    """how many of the breakers are in the first n; ties shared evenly"""
    s = np.asarray(s, float); y = np.asarray(y, float); o = np.argsort(-s, kind="stable"); s, y = s[o], y[o]; n = min(int(n), len(s)); c = s[n - 1]; a, b = np.searchsorted(-s, -c, "left"), np.searchsorted(-s, -c, "right"); return y[:a].sum() + y[a:b].sum() * (n - a) / (b - a)


def matched(f, x, base):
    """rate of the systems with a sign against systems without it in the same state, size class, kind of source and year"""
    c = f.state + "|" + pd.cut(f["pop"], [-1, 2, 2.7, 3.52, 4, 9]).astype(str) + "|" + f.GW_SW_CODE.astype(str) + "|" + f.year.astype(str); e = c.map(f.y[base].groupby(c[base]).mean()); m = x & e.notna(); return dict(systems=int(m.sum()), rate=round(float(f.y[m].mean()), 4), same_kind_without=round(float(e[m].mean()), 4), ratio=round(float(f.y[m].mean() / e[m].mean()), 2))


def look(stamp, model):
    M, c = model; start = pd.Timestamp(stamp[:8]); f = panel(COPIES[stamp], start); f["ours"] = M.predict(f[c].astype("float32")); o = official(stamp); f["epa"] = f.index.isin(set(o.PWSID[o.on])); f["simple"] = f.h_quarters - f.h_last / 60; f["year1"] = f.h0_1 - f.h_last / 60; return f


def compare(stamps, model):
    from concurrent.futures import ThreadPoolExecutor
    [data(k) for k in "vps"]
    with ThreadPoolExecutor(3) as ex: F = dict(zip(stamps, ex.map(lambda t: look(t, model), stamps)))
    J = {}; K = ("simple", "year1", "ours")
    for t, f in F.items():
        n = int(f.epa.sum()); y = f.y; under = f.order_open > 0; g = f[f.clean3]; J[t[:8]] = dict(systems=len(f), broke=int(y.sum()), people_millions=round(float(f.people[y].sum() / 1e6), 1), list=n, epa=int(y[f.epa].sum()), **{k: round(float(caught(f[k], y, n))) for k in K}, epa_rate=round(float(y[f.epa].mean()), 3), acute=dict(all=int(f.y_acute.sum()), epa=int(f.y_acute[f.epa].sum()), **{k: round(float(caught(f[k], f.y_acute, n))) for k in K}),
            under_order=dict(systems=int(under.sum()), on_epa_list=int((under & f.epa).sum()), broke=int(y[under].sum()), rate=round(float(y[under].mean()), 3)), neither=dict(broke=int(y[~under & ~f.epa].sum())), said=round(float(f.ours.sum())), top500=[round(float(f.nlargest(500, "ours").ours.mean()), 3), round(float(f.nlargest(500, "ours").y.mean()), 3)],
            clean=dict(systems=len(g), broke=int(g.y.sum()), **{f"{N}_{k}": round(float(caught(g[k] if k != "missed" else g.t0_1 + g.t1_2 + g.t2_3, g.y, N))) for N in (500, 2500) for k in ("simple", "missed", "state_rate", "county_rate", "bad5", "ours")}))
    A = pd.concat(F.values()); c = A.clean3; t = A.t0_1 + A.t1_2 + A.t2_3; T = {k: sum(J[q][k] for q in J) for k in ("broke", "list", "epa", *K)}; boot = np.random.default_rng(1); st = sorted(A.state.unique()); q = {k: np.zeros((len(F), len(st))) for k in ("epa", *K)}
    for i, f in enumerate(F.values()):
        for k in q: m = f.epa if k == "epa" else f[k].rank(ascending=False, method="first") <= f.epa.sum(); q[k][i] = f.y[m].groupby(f.state[m]).sum().reindex(st).fillna(0)
    B = np.array([[q[k][:, w].sum() for k in q] for w in (boot.integers(0, len(st), len(st)) for _ in range(2000))]); J["together"] = dict(T, simple_to_epa=round(T["simple"] / T["epa"], 2), simple_to_epa_95=np.percentile(B[:, 1] / B[:, 0], [2.5, 97.5]).round(2).tolist(), ours_to_epa=round(T["ours"] / T["epa"], 2), ours_to_epa_95=np.percentile(B[:, 3] / B[:, 0], [2.5, 97.5]).round(2).tolist(), ours_to_simple=round(T["ours"] / max(T["simple"], T["year1"]), 3), under_order_rate=round(sum(J[q]["under_order"]["broke"] for q in [t[:8] for t in F]) / sum(J[t[:8]]["under_order"]["systems"] for t in F), 3), missed_test=matched(A, c & (t > 0), c & (t == 0)), missed_ten=matched(A, c & (t >= 10), c & (t == 0)), clean_ours_to_best=round(sum(J[t[:8]]["clean"]["2500_ours"] for t in F) / max(sum(J[t[:8]]["clean"][f"2500_{k}"] for t in F) for k in ("simple", "missed", "state_rate", "county_rate", "bad5")), 2))
    return J, F


def orders(lo, hi, last, group=None, kind="formal"):
    """water systems after their first formal order (five quiet years before) for a health violation: the share breaking the same kind of limit again in year 1, 2, 3 ..."""
    v = data("v"); h = v[v.health]; p = data("p").drop_duplicates("PWSID").set_index("PWSID"); o = h[h[kind].notna() & (h.group.eq(group) if group else True)][["PWSID", kind, "begin", "group"]].sort_values(kind); o = o[(o[kind] - o.begin).dt.days.between(0, 1826)]; prev = o.groupby("PWSID")[kind].shift(); f = o[(prev.isna() | ((o[kind] - prev).dt.days > 1826)) & o[kind].dt.year.between(lo, hi)].drop_duplicates("PWSID")
    w = h.merge(f[["PWSID", kind, "group"]].rename(columns={kind: "at", "group": "og"}), on="PWSID"); w = w[w.group == w.og]; w["k"] = np.floor((w.begin - w["at"]).dt.days / 365.25); off = f.PWSID.map(p.off); R = []
    for k in range(8):
        end = f[kind] + pd.DateOffset(years=k + 1); z = f[(end <= pd.Timestamp(last)) & ~(off < end)]
        if len(z) > 30: R.append([k + 1, len(z), round(float(z.PWSID.isin(set(w.PWSID[w.k == k])).mean()), 3)])
    return dict(orders=len(f), years=R)


SETS = {"dev": [(f"{y}-09-30", f"{y}-12-31") for y in range(2008, 2016)] + [("2016-03-31", "2016-06-30"), ("2016-09-30", "2016-12-31")],           # answers to the end of 2017
        "final": [(f"{y}-09-30", f"{y}-12-31") for y in range(2009, 2020)] + [("2020-03-31", "2020-06-30"), ("2020-06-30", "2020-09-30")],           # answers to September 2021
        "now": [(f"{y}-09-30", f"{y}-12-31") for y in range(2011, 2024)] + [("2024-03-31", "2024-06-30"), ("2024-06-30", "2024-09-30"), ("2024-09-30", "2024-12-31")]}      # answers to the end of 2025


def train(a="now"):
    import joblib
    from concurrent.futures import ThreadPoolExecutor
    [data(k) for k in "vps"]
    with ThreadPoolExecutor(3) as ex: P = list(ex.map(lambda q: panel(*q), SETS[a]))
    joblib.dump(fit(P), D / f"model_{a}.joblib"); print(a, sum(map(len, P)), "rows")


def seal(dry=False):
    """the chance of every active community system to break a health limit in 2027, from the file of the third quarter of 2026"""
    import hashlib, joblib, datetime
    if not (D / "model_now.joblib").exists(): train("now")
    M, c = joblib.load(D / "model_now.joblib"); f = panel("2026-09-30", "2026-12-31"); f["p"] = M.predict(f[c].astype("float32")); e = pd.read_csv(D / "flags.csv").drop_duplicates("PWSId").set_index("PWSId"); f["epa"] = f.index.isin(set(e.index[e.SeriousViolator.eq("Yes")])); f["year1"] = f.h0_1 - f.h_last / 60; f = f.sort_values("p", ascending=False); f.to_parquet(D / "sealed_2027.parquet"); n = int(f.epa.sum())
    J = dict(made=datetime.datetime.now().isoformat(timespec="minutes"), what="Chance that each active US community water system has a new health-based violation beginning in 2027 (any rule except the lead inventory paperwork, code 2E)", source="EPA Safe Drinking Water files, third quarter of 2026; EPA's own priority flags as of December 23, 2026", systems=len(f), expected=round(float(f.p.sum())), epa_list=n, claims=[f"With {n} systems each, our list catches at least 1.4 times as many breakers as EPA's", "The number of breakers is within 20% of the expected", "Without the systems under an open formal order (listed here) on either side, ours still catches at least 1.2 times as many, lists as long as what is left of EPA's", "Of the systems under an open formal order at least 45% break a limit again"], chance={k: round(float(v), 4) for k, v in f.p.items()}, epa=f.index[f.epa].tolist(), rule=f.year1.nlargest(n).index.tolist(), under_order=f.index[f.order_open > 0].tolist()); J["sha256"] = hashlib.sha256(json.dumps(J, sort_keys=True).encode()).hexdigest(); o = D / "dry.json" if dry else Path("ledger/world2027/tapwater_2027.json"); assert dry or not o.exists(), "already sealed"; o.write_text(json.dumps(J)); print(J["made"], J["sha256"][:12], len(f), "expected", J["expected"], "list", n, "expected in ours", round(float(f.p.head(n).sum())), "in EPA's", round(float(f.p[f.epa].sum())), "last twelve months to June 2026:", int(data("v")[data("v").health & data("v").begin.between("2025-07-01", "2026-06-30")].PWSID.nunique()))


def dev():
    import joblib
    J, _ = compare([t for t in list(COPIES)[:3] if (D / "echo" / f"{t}.zip").exists() or (D / f"flag_{t}.parquet").exists()], joblib.load(D / "model_dev.joblib")); print(json.dumps(J, indent=1))


def exam():
    """the one look: four of EPA's own lists, 2021 to 2025, followed for 12 months each"""
    import joblib
    OUT.mkdir(parents=True, exist_ok=True); J, F = compare(list(COPIES)[3:], joblib.load(D / "model_final.joblib")); T = [q for q in J if q != "together"]; J["claims"] = {"1 rule to EPA": max(J["together"]["simple_to_epa"], round(J["together"]["year1"] / J["together"]["epa"], 2)), "2 ours to EPA": J["together"]["ours_to_epa"], "2 ours to best rule": J["together"]["ours_to_simple"], "3 each date": [[J[q]["epa"], J[q]["year1"], J[q]["ours"]] for q in T], "4 under order break": J["together"]["under_order_rate"], "4 not on the list": round(1 - sum(J[q]["under_order"]["on_epa_list"] for q in T) / sum(J[q]["under_order"]["systems"] for q in T), 3), "6 clean": J["together"]["clean_ours_to_best"], "7 missed test": J["together"]["missed_test"]["ratio"], "8 said and came": [sum(J[q]["said"] for q in T), J["together"]["broke"]]}
    J["orders"] = {str(g): orders(2016, 2020, "2026-03-31", g) for g in (None, "arsenic", "radioactive", "nitrate", "byproducts")}; J["fixes"] = {str(g): orders(2016, 2020, "2026-03-31", g, "fixed") for g in (None, "arsenic", "byproducts")}; (OUT / "exam.json").write_text(json.dumps(J, indent=1)); pd.concat(F.values()).to_parquet(D / "exam.parquet"); print(json.dumps(J))


def fair():
    """second looks at the same four lists: is the comparison unfair to the EPA?"""
    import joblib
    M, c = joblib.load(D / "model_final.joblib"); [data(k) for k in "vps"]; T = list(COPIES)[3:]; f = pd.read_parquet(D / "exam.parquet"); f["date"] = f.groupby(level=0).cumcount(); K = ("epa", "year1", "simple", "ours"); R = {}
    J = json.loads((OUT / "exam.json").read_text()); f["date"] = np.repeat(range(len(T)), [J[t[:8]]["systems"] for t in T]); top = lambda g, k, n: g.epa if k == "epa" else g[k].rank(ascending=False, method="first") <= n
    def run(m):
        r = dict(list=0, broke=0, **{k: 0 for k in K}, **{f"people_{k}": 0. for k in K})
        for _, g in f[m].groupby("date"):
            n = int(g.epa.sum()); r["list"] += n; r["broke"] += int(g.y.sum())
            for k in K: t = top(g, k, n) & g.y; r[k] += int(t.sum()); r[f"people_{k}"] += float(g.people[t].sum() / 1e6)
        return {k: round(v, 1) for k, v in r.items()}
    R["all"] = run(f.ours > -1); R["no open formal order"] = run(f.order_open == 0); G = {}
    for (_, s), g in f.groupby(["date", "state"]):
        n = int(g.epa.sum()); w = G.setdefault(s, [0] * 5); G[s] = [a + b for a, b in zip(w, [n] + [int(g.y[top(g, k, n)].sum()) if n else 0 for k in K])]
    q = [w for w in G.values() if w[0]]; R["every state its own list"] = dict(zip(K, map(int, np.sum(q, 0)[1:])), states=len(q), ours_ahead=sum(w[4] > w[1] for w in q), ours_behind=sum(w[4] < w[1] for w in q)); L = {}
    for _, g in f.groupby("date"):
        t = top(g, "ours", int(g.epa.sum()))
        for s, v in ((g.y & t).groupby(g.state).sum() - (g.y & g.epa).groupby(g.state).sum()).items(): L[s] = L.get(s, 0) + int(v)
    S = sorted(L, key=L.get)[::-1]; R["without the five states that help us most"] = dict(run(~f.state.isin(S[:5])), states=S[:5]); e, b = f[f.epa], f[f.h0_1 > 0]; R["on the list, no health violation in five years"] = dict(share=round(float((e.h_quarters == 0).mean()), 3), broke=round(float(e.y[e.h_quarters == 0].mean()), 3), others_on_the_list=round(float(e.y[e.h_quarters > 0].mean()), 3), all_systems=round(float(f.y.mean()), 3)); R["broke a limit last year"] = dict(systems=len(b), on_the_list=round(float(b.epa.mean()), 3), again=round(float(b.y.mean()), 3), again_not_listed=round(float(b.y[~b.epa].mean()), 3))
    R["said and came"] = [[round(float(g.ours.mean()), 3), round(float(g.y.mean()), 3), len(g)] for _, g in f.groupby(pd.cut(f.ours, [0, .02, .05, .1, .2, .4, .6, .8, 1]))]; old = [0] * 5
    for t in T:      # our data one quarter older, in case EPA's list was made from older data
        z = pd.Timestamp(t[:8]); g = panel(str((pd.Timestamp(COPIES[t]) - pd.offsets.QuarterEnd()).date()), z); g["ours"] = M.predict(g[c].astype("float32")); o = official(t); g["epa"] = g.index.isin(set(o.PWSID[o.on])); g["simple"] = g.h_quarters - g.h_last / 60; g["year1"] = g.h0_1 - g.h_last / 60; n = int(g.epa.sum()); old = [a + b for a, b in zip(old, [n] + [int(g.y[top(g, k, n)].sum()) for k in K])]
    R["our data one quarter older"] = dict(zip(("list", *K), old)); (OUT / "fair.json").write_text(json.dumps(R, indent=1)); print(json.dumps(R))


if __name__ == "__main__": dict(fair=fair, table=table, dev=dev, exam=exam, seal=seal, dry=lambda: seal(True), train=lambda: train(*sys.argv[2:]))[sys.argv[1]]()
