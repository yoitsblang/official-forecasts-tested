"""F572: how long firms last, read from the licence numbers missing in a list of valid licences. Rules: research/gapclock/PLAN.md
python -m augur.gapclock get | usable | practice | exam | cars"""
import io, re, sys
import numpy as np, pandas as pd, requests

D = "AUGUR_DATA/gapclock/"
TRADES = "BAK CFO DCCC DCFH DMCR ECD FDR GRF HCA HCL HIC HOD LCA LCT LGB LIP LIR LRW LSA MCO MFG NHC PCY PMBR RDS RGD".split()
TODAY = pd.Timestamp("2026-12-30")


def get():
    for t in TRADES:
        r = requests.get("https://data.ct.gov/resource/ngch-56tr.csv", params={"$select": "credentialid,type,businessname,name,credentialnumber,credentialtype,credential,status,active,issuedate,expirationdate", "$where": f"credentialtype='{t}'", "$limit": 400000}, headers={"User-Agent": "ResearchClient/1.0"}, timeout=300)
        r.raise_for_status(); open(D + t + ".csv", "wb").write(r.content); print(t, r.text.count("\n"), flush=True)


def ns(d): return pd.Series(pd.to_datetime(d)).astype("datetime64[ns]").astype("int64")


def norm(s): return s.fillna("").str.upper().str.replace(r"[^A-Z0-9 ]", "", regex=True).str.replace(r"\b(LLC|INC|CORP|CORPORATION|INCORPORATED|LTD|CO|COMPANY|THE|LIMITED LIABILITY COMPANY)\b", "", regex=True).str.replace(r"\s+", " ", regex=True).str.strip()


def register():
    """Founding date for every firm name that stands only once in the company register."""
    r = pd.read_csv("AUGUR_DATA/liens/ct_reg.csv", dtype=str, usecols=["name", "date_registration"]); r["k"] = norm(r.name if False else r["name"]); r["d"] = pd.to_datetime(r.date_registration, errors="coerce"); r = r[(r.k != "") & (r.d > "1800-01-01")]
    return r[~r.k.duplicated(keep=False)].set_index("k").d


def load(t):
    d = pd.read_csv(D + t + ".csv", dtype=str); d["n"] = pd.to_numeric(d.credentialnumber.str.extract(r"(\d+)")[0], errors="coerce"); d["i"] = pd.to_datetime(d.issuedate, errors="coerce"); d["on"] = d.status.fillna("").str.startswith("ACTIVE") | d.status.isin(["APPROVED"])
    return d.dropna(subset=["n"]).drop_duplicates("n")


def usable(show=True):
    out = []
    for t in TRADES:
        d = load(t); x = d[d.i.notna() & (d.i > "1990")]; c = x.n.corr(x.i.astype("int64"), method="spearman"); ok = c >= .95 and d.on.sum() >= 300; out += [t] if ok else []
        if show: print(t, "rows", len(d), "valid", int(d.on.sum()), "step", round(c, 3), "USABLE" if ok else "")
    if show: print(len(out), "usable; practice", out[::2], "exam", out[1::2])
    return out


def clock(n, f, win, q):
    """Date for every number: the q share point of the founding dates in a window of neighbouring valid numbers, made to rise. n sorted, f datetimes with gaps."""
    k = pd.Series(np.where(f.notna(), ns(f).astype(float), np.nan), index=n).dropna()
    r = k.rolling(win, center=True, min_periods=max(5, win // 4)).quantile(q).dropna(); a, b = np.maximum.accumulate(r.values), np.minimum.accumulate(r.values[::-1])[::-1]
    return r.index.values, (a + b) / 2


def estimate(n, f, win, q, years):
    """Share still valid for each issue year: valid numbers over all numbers handed out in that year."""
    o = np.argsort(n); n = np.asarray(n)[o]; f = pd.Series(pd.to_datetime(np.asarray(f)[o])); x, y = clock(n, f, win, q); out = {}
    if len(x) < 5: return pd.Series(dtype=float), (x, y)
    for j in years:
        a, b = [np.interp(pd.Timestamp(f"{z}-01-01").value, y, x, left=np.nan, right=n.max() if z > 2025 else np.nan) for z in (j, j + 1)]
        if np.isfinite(a) and np.isfinite(b) and b - a >= 10: out[j] = 100 * ((n >= a) & (n < b)).sum() / (b - a)
    return pd.Series(out, dtype=float), (x, y)


def truth(d): x = d[d.i.notna()]; g = x.groupby(x.i.dt.year).on.agg(["size", "mean"]); g = g[g["size"] >= 40]; return (g["mean"] * 100).loc[lambda s: s.index.isin(range(2008, 2025))]


def score(ts, win, q, reg, habit=None, show=False):
    E, H, DD, five = [], [], [], []
    for t in ts:
        d = load(t); v = d[d.on]; nm = v.businessname.where(v.businessname.notna(), v["name"]); f = norm(nm).map(reg); est, (x, y) = estimate(v.n.values, f.values, win, q, range(2008, 2025)); tr = truth(d); j = est.index.intersection(tr.index); e = est[j] - tr[j]; E.append(e.abs())
        if habit is not None: H.append((habit.reindex(j) - tr[j]).abs())
        z = d[d.i.dt.year.between(2008, 2024)]; g = (np.interp(z.n, x, y, left=np.nan, right=np.nan) if len(x) > 4 else np.full(len(z), np.nan)) ; g = (g - ns(z.i).values) / 86400e9 / 30.44; DD.append(pd.Series(g).abs()); s5 = [w for w in (2020, 2021, 2022) if w in j]; five.append((t, est[s5].mean(), tr[s5].mean()))
        if show: print(t, "matched", round(f.notna().mean(), 2), "years", len(j), "mean error", round(e.mean(), 1), "abs", round(e.abs().median(), 1), "date error months", round(pd.Series(g).median(), 1)); print("   est", est[j].round(0).astype(int).to_dict()); print("   true", tr[j].round(0).astype(int).to_dict())
    E = pd.concat(E); F = pd.DataFrame(five, columns=["t", "est", "true"]); out = dict(err=E.median(), mean=E.mean(), date=pd.concat(DD).median(), rank=F.est.corr(F.true, method="spearman"))
    if habit is not None: out["habit"] = pd.concat(H).mean()
    return out


def wheel(n, end, f, cap=3.0, step=1.0, start="1975-01"):
    """Second clock: the most likely steadily rising month of issue for every valid number, from the month in which the licence ends (0 = same month) and the founding date."""
    M = pd.period_range(start, "2026-12", freq="M"); mo = M.month.values; T = len(M); o = np.argsort(n); n = np.asarray(n)[o]; e = pd.to_datetime(np.asarray(end)[o]); f = pd.to_datetime(np.asarray(f)[o])
    fi = np.where(pd.isna(f), -1, (f.year - M[0].year) * 12 + f.month - 1); em = np.where(pd.isna(e), 0, e.month); best = np.zeros(T); back = np.zeros((len(n), T), dtype=np.int16)
    for i in range(len(n)):
        if i: g = np.minimum.accumulate(best); arg = np.where(best <= g, np.arange(T), 0); back[i] = np.maximum.accumulate(arg); best = g
        d = np.abs(mo - em[i]); c = np.minimum(np.minimum(d, 12 - d) * step, cap) if em[i] else 0.0; best = best + c + ((np.arange(T) < fi[i]) * cap if fi[i] > 0 else 0)
    t = np.zeros(len(n), dtype=int); t[-1] = T - 1 - int(np.argmin(best[::-1])); 
    for i in range(len(n) - 1, 0, -1): t[i - 1] = back[i][t[i]]
    return n, M[t].to_timestamp()


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "get": get()
    if a == "usable": usable()
    if a == "practice":
        reg = register(); P = usable(False)[::2]
        for w in (15, 25, 41, 61):
            for q in (.6, .7, .8, .9, .95): print(w, q, {k: round(v, 2) for k, v in score(P, w, q, reg).items()}, flush=True)
    if a == "exam":
        reg = register(); u = usable(False); ok = lambda t: (lambda d: norm(d[d.on].businessname.where(d[d.on].businessname.notna(), d[d.on]["name"])).map(reg).notna().mean())(load(t))
        S = {t: ok(t) for t in u}; print({k: round(v, 2) for k, v in S.items()}); P, E = [t for t in u[::2] if S[t] >= .6], [t for t in u[1::2] if S[t] >= .6]; h = pd.DataFrame({t: truth(load(t)) for t in P}).mean(axis=1); print("habit from", P, h.round(0).to_dict()); print("exam", E); print({k: round(float(v), 2) for k, v in score(E, 41, .8, reg, h, True).items()})
    if a == "cars":
        reg = register(); c = pd.read_csv("AUGUR_DATA/carshop/lic.csv", dtype=str); c["dba"] = c.dba_indicator.notna(); c["n"] = pd.to_numeric(c.license_num.str[1:], errors="coerce"); c["f"] = norm(c.business_name).map(reg); c.loc[c.dba, "f"] = pd.NaT
        for k in ("R", "U", "N"):
            v = c[c.license_num.str[0] == k].sort_values("dba").groupby("n").agg(f=("f", "first")).reset_index(); est, (x, y) = estimate(v.n.values, v.f.values, 41, .8, range(2000, 2026)); g = v.n.sort_values().diff()
            print(k, "valid", len(v), "matched", round(v.f.notna().mean(), 2), "numbers", int(v.n.min()), int(v.n.max()), "biggest gaps", g.nlargest(4).astype(int).tolist(), "at", v.n.sort_values()[g.nlargest(4).index].astype(int).tolist()); print("   ", est.round(0).to_dict()); print("    dates", {int(a): str(pd.Timestamp(int(b)).date()) for a, b in list(zip(x, y))[::max(1, len(x) // 12)]})
    if a == "wheel":
        reg = register()
        for t in sys.argv[2:]:
            d = load(t); v = d[d.on & d.i.notna()].copy(); nm = v.businessname.where(v.businessname.notna(), v["name"]); f = norm(nm).map(reg); e = pd.to_datetime(v.expirationdate); print(t, "end month = issue month", round((e.dt.month == v.i.dt.month).mean(), 2), "one before", round(((v.i.dt.month - e.dt.month) % 12 == 1).mean(), 2))
            for cap in (2, 3, 4):
                n, w = wheel(v.n.values, e.values, f.values, cap); z = v.sort_values("n"); g = (ns(w).values - ns(z.i).values) / 86400e9 / 30.44; g = pd.Series(g)[z.i.values >= np.datetime64("2008-01-01")]; print("  cap", cap, "middle date error", round(g.abs().median(), 1), "90%", round(g.abs().quantile(.9), 1))
    if a == "wheelcars":
        reg = register(); c = pd.read_csv("AUGUR_DATA/carshop/lic.csv", dtype=str); c["dba"] = c.dba_indicator.notna(); c["n"] = pd.to_numeric(c.license_num.str[1:], errors="coerce"); c["f"] = norm(c.business_name).map(reg); c.loc[c.dba, "f"] = pd.NaT; c["e"] = pd.to_datetime(c.license_expiration); out = {}
        for k, nm in (("R", "repair shops"), ("U", "used car dealers"), ("N", "new car dealers")):
            v = c[c.license_num.str[0] == k].sort_values("dba").groupby("n").agg(f=("f", "first"), e=("e", "first")).reset_index(); n, w = wheel(v.n.values, v.e.values, v.f.values); w = pd.Series(pd.to_datetime(w), index=n); fit = ((w.dt.month.values - v.sort_values("n").e.dt.month.values) % 12 == 0).mean()
            x, y = clock(n, v.sort_values("n").f, 41, .8); q = w[w >= "2000-01-01"]; gap = (np.interp(q.index, x, y) - ns(q).values) / 86400e9 / 30.44; first = w.groupby(w.dt.year).agg(lambda s: s.index.min()); valid = w.groupby(w.dt.year).size(); yr = range(2000, 2026); r = {}
            for j in yr:
                if j in first.index and j + 1 in first.index: r[j] = (int(first[j + 1] - first[j]), int(valid[j]), round(100 * valid[j] / (first[j + 1] - first[j]), 1))
            print(nm, "valid", len(v), "month fits", round(fit, 2), "two clocks differ, months", round(np.nanmedian(np.abs(gap)), 1)); print(pd.DataFrame(r, index=["handed out", "valid", "share"]).T.to_string()); out[nm] = pd.DataFrame(r, index=["handed", "valid", "share"]).T
        pd.concat(out).to_csv("AUGUR_DATA/carshop/gapclock.csv")
