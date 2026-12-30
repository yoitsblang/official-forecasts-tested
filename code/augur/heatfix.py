"""F607: heat complaints in New York after a violation and after a new boiler. Plan: research/heatfix/PLAN.md
python -m augur.heatfix base | practice | exam"""
import sys, json
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
D = DATA / "heatfix"; OUT = Path(__file__).resolve().parents[1] / "research/heatfix"
STEP = [-1, 0, 1, 4, 9, 19, 1e9]; FINE = list(range(4, 21)) + [25, 30, 40, 60, 100, 200, 1e9]


def base():
    c = pd.concat([pd.read_csv(D / f"c{y}.csv", dtype={"building_id": str, "apartment": str}) for y in range(2016, 2027)], ignore_index=True); c = c[c.problem_code.ne("HEAT ON IN SUMMER") & c.building_id.notna()]; c["d"] = pd.to_datetime(c.received_date.str[:10]); s = c.status_description.fillna("")
    c["out"] = np.select([s.str.contains(r"iolations were issued|violation was issued|Section 8 Failure"), s.str.contains(r"not able to gain access|unable to access|unable to complete the inspection|unable to gain access|did not have enough time")], ["violation", "no access"], "other")
    c["dup"] = c.problem_duplicate_flag.eq("Y"); c = c[["complaint_id", "building_id", "d", "apartment", "dup", "out"]].sort_values("dup").drop_duplicates("complaint_id"); c["S"] = np.where(c.d.dt.month >= 10, c.d.dt.year, np.where(c.d.dt.month <= 5, c.d.dt.year - 1, 0)); c.to_parquet(D / "c.parquet"); print(len(c), c.d.min(), c.d.max(), c.out.value_counts().to_dict(), c.S.value_counts().sort_index().to_dict(), "flagged repeated", round(c.dup.mean(), 3))
    v = pd.read_csv(D / "viol.csv", dtype=str); v["d"] = pd.to_datetime(v.inspectiondate.str[:10], errors="coerce"); v["S"] = np.where(v.d.dt.month >= 10, v.d.dt.year, np.where(v.d.dt.month <= 5, v.d.dt.year - 1, 0)); v[["violationid", "buildingid", "boro", "d", "ordernumber", "S"]].to_parquet(D / "v.parquet"); print("violations", len(v), v.ordernumber.value_counts().to_dict(), v.S.value_counts().sort_index().to_dict())
    b = pd.read_csv(D / "bldg.csv", dtype=str); print("buildings", len(b), b.bin.notna().mean()); p = pd.read_csv(D / "permits.csv", dtype=str); p["d"] = pd.to_datetime(p.issued_date.str[:10], errors="coerce"); t = p.job_description.fillna("").str.upper(); q = t.str.contains(r"REPLAC|\bNEW\b|INSTALL") & t.str.contains("BOILER"); no = t.str.contains(r"REGIST|TEMPORAR|INSPECTION ONLY|FOR INSPECTION|NEW BUILDING|\bNB\b|MOBILE"); p["use"] = q & ~no; print("permits", len(p), "used", int((p.use & p.filing_reason.eq('Initial Permit')).sum())); m = b[b.bin.notna()].drop_duplicates("bin").set_index("bin").buildingid; p["building_id"] = p.bin.map(m); p[["building_id", "bin", "d", "use", "filing_reason", "job_description"]].to_parquet(D / "p.parquet"); print("with a housing building number", round(p[p.use].building_id.notna().mean(), 3))


def ratio(t, u, cells, y, boot=500, seed=0):
    """events of the treated / events expected from the untreated of the same cell"""
    a = pd.concat([t.assign(w=1), u.assign(w=0)], ignore_index=True); g = a.groupby(cells, observed=True).ngroup().values; w = a.w.values; Y = a[y].values.astype(float); n = g.max() + 1; b, inv = np.unique(a.building_id.values, return_inverse=True); rng = np.random.default_rng(seed)
    def f(k):
        nt, nu = np.bincount(g, k * w, n), np.bincount(g, k * (1 - w), n); yt, yu = np.bincount(g, k * w * Y, n), np.bincount(g, k * (1 - w) * Y, n); ok = (nt > 0) & (nu > 0); return yt[ok].sum() / (nt[ok] * yu[ok] / nu[ok]).sum(), nt[ok].sum(), yt[ok].sum() / nt[ok].sum(), (nt[ok] * yu[ok] / nu[ok]).sum() / nt[ok].sum()
    m = f(np.ones(len(a))); B = [f(rng.poisson(1, len(b))[inv].astype(float))[0] for _ in range(boot)]; return dict(ratio=round(m[0], 3), low=round(float(np.quantile(B, .025)), 3), high=round(float(np.quantile(B, .975)), 3), used=int(m[1]), of=len(t), per_building=round(m[2], 2), others=round(m[3], 2))


def seasons(c, v, SS, k=5, unit="complaints", min_apts=1):
    if unit == "days": c = c.drop_duplicates(["building_id", "d"])
    n = c[c.S > 0].groupby(["building_id", "S"]).size().unstack(fill_value=0); a = c[c.S > 0].groupby(["building_id", "S"]).apartment.nunique(); vs = set(zip(v.buildingid, v.S)); bo = pd.read_csv(D / "bldg.csv", dtype=str, usecols=["buildingid", "boro"]).drop_duplicates("buildingid").set_index("buildingid").boro; oc = c[c.S > 0].groupby(["building_id", "S", "out"]).size().unstack(fill_value=0); L = []
    for s in SS:
        x = pd.DataFrame(dict(now=n[s], prev=n[s - 1], nxt=n[s + 1])); x = x[x.now >= k].reset_index(); x["S"] = s; L.append(x)
    x = pd.concat(L, ignore_index=True); key = pd.MultiIndex.from_arrays([x.building_id, x.S]); x["apts"] = a.reindex(key).values; x["viol"] = [z in vs for z in zip(x.building_id, x.S)]; o = oc.reindex(key).fillna(0); x["o_v"], x["o_n"] = o["violation"].values, o["no access"].values; x["boro"] = x.building_id.map(bo).fillna("?"); x["cn"] = pd.cut(x.now, FINE if k >= 5 else [2, 3] + FINE, labels=False); x["cp"] = pd.cut(x.prev, STEP, labels=False); return x[x.apts >= min_apts]


def violations(SS, **kw):
    c, v = pd.read_parquet(D / "c.parquet"), pd.read_parquet(D / "v.parquet"); x = seasons(c, v, SS, **kw); O = {}
    for n, q in (("with", x[x.viol]), ("without", x[~x.viol])): r = (q.nxt / q.now - 1); O[n] = dict(buildings=len(q), complaints=int(q.now.sum()), next=int(q.nxt.sum()), change=round(q.nxt.sum() / q.now.sum() - 1, 3), middle=round(float(r.median()), 3), mean_of_changes=round(float(r.mean()), 3), before=int(q.prev.sum()))
    O["like with like"] = ratio(x[x.viol], x[~x.viol], ["S", "boro", "cn", "cp"], "nxt"); h = x[(x.o_v + x.o_n) > 0]; O["violation against no access"] = ratio(h[h.viol], h[~h.viol & (h.o_v == 0)], ["S", "boro", "cn", "cp"], "nxt"); return O, x


def boilers(a, b, k=5, unit="complaints", controls=5, seed=0):
    c = pd.read_parquet(D / "c.parquet"); p = pd.read_parquet(D / "p.parquet"); anyp = set(p.building_id.dropna()); q = p[p.use & p.filing_reason.eq("Initial Permit") & p.building_id.notna()].sort_values("d").drop_duplicates("building_id"); q = q[(q.d >= a) & (q.d <= b)]
    if unit == "days": c = c.drop_duplicates(["building_id", "d"])
    bo = pd.read_csv(D / "bldg.csv", dtype=str, usecols=["buildingid", "boro"]).drop_duplicates("buildingid").set_index("buildingid").boro; ids = np.sort(c.building_id.unique()); ix = pd.Series(np.arange(len(ids)), ids); m0 = pd.Period("2016-07", "M").ordinal; mm = pd.PeriodIndex(c.d, freq="M").asi8 - m0; T = mm.max() + 1; M = np.zeros((len(ids), T + 1), np.int32); np.add.at(M, (ix[c.building_id].values, mm + 1), 1); M = M.cumsum(1); S = lambda i, u, w: M[i, np.clip(w, 0, T)] - M[i, np.clip(u, 0, T)]
    B = pd.Series(ids).map(bo).fillna("?").values; free = np.array([z not in anyp for z in ids]); rng = np.random.default_rng(seed); step = [0, 1, 2, 3, 5, 7, 10, 15, 20, 30, 50, 80, 1e9]; cut = lambda z: np.searchsorted(step, z, side="right"); R = []; last = pd.Period("2026-11", "M").ordinal - m0
    for z in q.itertuples():
        if z.building_id not in ix.index: continue
        i = ix[z.building_id]; t = pd.Period(z.d, "M").ordinal - m0; e, l = S(i, t - 24, t - 12), S(i, t - 12, t)
        if e + l < k: continue
        E, F = S(slice(None), t - 24, t - 12), S(slice(None), t - 12, t); o = np.flatnonzero(free & (B == B[i]) & (cut(E) == cut(e)) & (cut(F) == cut(l)) & (E + F >= k)); o = rng.choice(o, min(controls, len(o)), replace=False) if len(o) else o; r = dict(id=z.building_id, d=z.d, e=e, l=l, n=len(o), ce=S(o, t - 24, t - 12).mean() if len(o) else np.nan, cl=S(o, t - 12, t).mean() if len(o) else np.nan)
        for y in (1, 2, 3):
            if t + 12 * y - 1 <= last: r[f"y{y}"] = S(i, t + 1 + 12 * (y - 1), t + 1 + 12 * y); r[f"c{y}"] = S(o, t + 1 + 12 * (y - 1), t + 1 + 12 * y).mean() if len(o) else np.nan
        R.append(r)
    R = pd.DataFrame(R); O = dict(buildings=len(R), matched=int((R.n > 0).sum()), before_2=round(R.e.mean(), 2), before_1=round(R.l.mean(), 2)); K = R[R.n > 0]; O["others before"] = [round(K.ce.mean(), 2), round(K.cl.mean(), 2), "theirs", round(K.e.mean(), 2), round(K.l.mean(), 2)]
    for y in (1, 2, 3):
        if f"y{y}" not in K: continue
        g = K.dropna(subset=[f"y{y}"]); f = lambda h: h[f"y{y}"].sum() / h[f"c{y}"].sum(); bt = [f(g.sample(len(g), replace=True, random_state=s)) for s in range(500)]; w = R.dropna(subset=[f"y{y}"]); O[f"year {y}"] = dict(n=len(g), ratio=round(f(g), 3), low=round(float(np.quantile(bt, .025)), 3), high=round(float(np.quantile(bt, .975)), 3), new=round(g[f"y{y}"].mean(), 2), others=round(g[f"c{y}"].mean(), 2), still_complaining=round((w[f"y{y}"] > 0).mean(), 3), still_5=round((w[f"y{y}"] >= 5).mean(), 3))
    return O, R


def run(name, SS, a, b):
    v, _ = violations(SS); w, _ = boilers(a, b); J = dict(violations=v, boilers=w); print(json.dumps(J, indent=1)); (OUT / f"{name}.json").write_text(json.dumps(J, indent=1))


if __name__ == "__main__":
    k = sys.argv[1]
    if k == "base": base()
    if k == "practice": run(k, range(2017, 2021), "2018-07-01", "2021-09-30")
    if k == "exam": run(k, range(2021, 2025), "2021-10-01", "2024-11-30")
