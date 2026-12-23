"""Part AX: highs and lows one to three days ahead at 127 US airports against the Weather Service's own guidance (research/LESSONS_PLAN.md; Claude, 2026-12-22).

python -m augur.ustemp table | run | attack        Inputs: the 19 UTC National Blend bulletin, its earlier runs, and its own older misses. No other weather model."""
from __future__ import annotations
import json, sys
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd
from .eurogrid import BASE
from .referee import blocks

D = DATA / "misses"; OUT = Path(__file__).resolve().parent.parent / "research/ustemp.json"; FE = "f sp r6 r12 r24 clim yday pair wsp sky dpt e1 e3 e7 e28 md28 oth7 near1 near7 all1 all7 hi lead sdoy cdoy lat lon n28".split()


def bulletin(st, folders=("nbs", "nbs2")):
    """Every high and low in the bulletins of one airport: issue, day, kind (1 high, 0 low), number, stated spread, wind, cloud, dew point."""
    L = []
    for d in folders:
        for p in sorted((D / d).glob(f"{st}_*.csv")):
            x = pd.read_csv(p, low_memory=False, usecols=lambda c: c in {"runtime", "ftime", "n_x", "txn", "xnd", "wsp", "sky", "dpt"}); v = pd.concat([pd.to_numeric(x[c], errors="coerce") for c in ("txn", "n_x") if c in x], axis=1).bfill(axis=1).iloc[:, 0]; x["v"] = v; x["xnd"] = pd.to_numeric(x.xnd, errors="coerce") if "xnd" in x else np.nan; x = x[x.v.notna()]; L.append(x[["runtime", "ftime", "v", "xnd", "wsp", "sky", "dpt"]])
    x = pd.concat(L); x["runtime"], x["ftime"] = pd.to_datetime(x.runtime), pd.to_datetime(x.ftime); x["hi"] = (x.ftime.dt.hour < 6).astype(int); x["d"] = x.ftime.dt.normalize() - pd.to_timedelta(x.hi, unit="D"); return x.drop_duplicates(["runtime", "ftime"])


def one(st, tr, ll, folders=("nbs", "nbs2")):
    x = bulletin(st, folders); h = x.runtime.dt.hour; x["iss"] = x.runtime.dt.normalize(); a = x[h.isin([18, 19])].copy(); a["lead"] = (a.d - a.iss).dt.days; a = a[a.lead.between(1, 3)].drop_duplicates(["iss", "d", "hi"], keep="last"); k = x.drop_duplicates(["runtime", "d", "hi"]).set_index(["runtime", "d", "hi"]).v
    for n, b in (("r6", 6), ("r12", 12), ("r24", 24)): a[n] = a.v.values - k.reindex(pd.MultiIndex.from_arrays([a.runtime - pd.Timedelta(hours=b), a.d, a.hi])).values
    t = tr.set_index("d"); t = t[~t.index.duplicated()].reindex(pd.date_range("1981-01-01", a.d.max())); doy = np.minimum(t.index.dayofyear, 365) - 1; m = (t.index.year <= 2010); c = {}
    for q in ("hi", "lo"): z = pd.Series(t[q].values[m]).groupby(doy[m]).mean().reindex(range(365)).interpolate().values; c[q] = np.convolve(np.r_[z[-15:], z, z[:15]], np.ones(31) / 31, "valid")
    j = np.minimum(a.d.dt.dayofyear.values, 365) - 1; H = a.hi.values == 1; a["a"] = np.where(H, t.hi.reindex(a.d).values, t.lo.reindex(a.d).values); a["clim"] = a.v - np.where(H, c["hi"][j], c["lo"][j]); y = a.iss - pd.Timedelta(days=1); a["yday"] = a.v - np.where(H, t.hi.reindex(y).values, t.lo.reindex(y).values); o = a.set_index(["iss", "d", "hi"]).v; a["pair"] = a.v.values - o.reindex(pd.MultiIndex.from_arrays([a.iss, a.d, 1 - a.hi])).values; a["e"] = a.a - a.v; R = []
    for (hi, ld), z in a.groupby(["hi", "lead"]):
        e = z.set_index("d").e.reindex(pd.date_range(z.d.min(), z.d.max())); s = e.shift(ld + 1); f = pd.DataFrame(dict(e1=s, e3=s.rolling(3, min_periods=1).mean(), e7=s.rolling(7, min_periods=3).mean(), e28=s.rolling(28, min_periods=10).mean(), md28=s.rolling(28, min_periods=10).median(), n28=s.abs().rolling(28, min_periods=10).mean())); R.append(z.merge(f, left_on="d", right_index=True, how="left"))      # the miss of day d is known two days later at the earliest: shift = lead + 1
    a = pd.concat(R); a["st"] = st; a["lat"], a["lon"] = ll; return a.rename(columns=dict(v="f", xnd="sp"))


def table(save=True, folders=("nbs", "nbs2"), truth=None):
    from .cpc import places
    P = places(); T = pd.read_parquet(D / "cpc/truth.parquet") if truth is None else truth; T["d"] = pd.to_datetime(T.d); G = dict(list(T.groupby("a"))); have = sorted({p.name.split("_")[0] for f in folders for p in (D / f).glob("*_*.csv")} & set(G) & set(P)); L = []
    for s in have: L.append(one(s, G[s], (P[s][0], P[s][1]) if P[s][0] > 0 else (P[s][1], P[s][0]), folders))
    A = pd.concat(L, ignore_index=True); A["oth7"] = A[["st", "iss", "lead", "hi"]].merge(A[["st", "iss", "lead", "hi", "e7"]].assign(hi=1 - A.hi), on=["st", "iss", "lead", "hi"], how="left").e7.values; u = A.drop_duplicates("st").set_index("st")[["lat", "lon"]]; r = np.radians(u.values); q = np.sin((r[:, None, 0] - r[None, :, 0]) / 2) ** 2 + np.cos(r[:, None, 0]) * np.cos(r[None, :, 0]) * np.sin((r[:, None, 1] - r[None, :, 1]) / 2) ** 2; km = 12742 * np.arcsin(np.sqrt(q)); W = ((km < 500) & (km > 0)).astype(float); L = []
    for (hi, ld), z in A.groupby(["hi", "lead"]):
        for n, w in (("near1", "e1"), ("near7", "e7")): g = z.pivot(index="iss", columns="st", values=w).reindex(columns=u.index); v = g.values; ok = np.isfinite(v); g[:] = (np.nan_to_num(v) @ W) / np.maximum(ok @ W, 1e-9); g = g.where((ok @ W) >= 1); z = z.merge(g.stack().rename(n).reset_index(), on=["iss", "st"], how="left"); z[n.replace("near", "all")] = z.iss.map(pd.Series(np.nanmean(v, 1), g.index))
        L.append(z)
    A = pd.concat(L, ignore_index=True); w = 2 * np.pi * A.d.dt.dayofyear / 365.25; A["sdoy"], A["cdoy"] = np.sin(w), np.cos(w); A = A[(A.e.abs() < 40) | A.e.isna()].reset_index(drop=True)
    if save: A.to_parquet(D / "ustemp.parquet"); print(A.shape, A.st.nunique(), A.iss.min(), A.iss.max(), A.groupby(["hi", "lead"]).e.agg(["size", "mean", lambda v: v.abs().mean()]).round(2).to_string())
    return A


def run(A=None, tag=""):
    import lightgbm as lgb
    A = pd.read_parquet(D / "ustemp.parquet") if A is None else A; A = A[A.e.notna() & A.iss.notna() & (A.d <= "2026-12-20")].reset_index(drop=True); A["lean"] = A.f + A.md28.fillna(0); Q = []
    for y in range(2021, 2027):
        tr = (A.d < f"{y}-01-01").values; te = (A.iss.dt.year == y).values & ~tr; q = A.loc[te, ["st", "iss", "d", "hi", "lead", "f", "a", "lean"]].copy()
        for k, o in (("mid", dict(objective="l1", n_estimators=500)), ("lo", dict(objective="quantile", alpha=.1, n_estimators=300)), ("hi80", dict(objective="quantile", alpha=.9, n_estimators=300))): q[k] = q.f + lgb.LGBMRegressor(**o, **BASE).fit(A.loc[tr, FE], A.e[tr]).predict(A.loc[te, FE])
        Q.append(q); print(y, int(tr.sum()), int(te.sum()), flush=True)
    Q = pd.concat(Q).reset_index(drop=True); Q.to_parquet(D / f"ustemp_scored{tag}.parquet"); score(Q, tag)


def score(Q, tag=""):
    e = {k: (Q[k] - Q.a).abs().values for k in ("mid", "f", "lean")}; wk = ((Q.d - pd.Timestamp("2021-01-04")).dt.days // 7).values; b = lambda i: dict(n=int(i.sum()), vs_guidance=blocks(e["mid"][i], e["f"][i], wk[i]), vs_shifted=blocks(e["mid"][i], e["lean"][i], wk[i]), miss_guidance=round(float(e["f"][i].mean()), 3), miss_ours=round(float(e["mid"][i].mean()), 3)); al = np.ones(len(Q), bool); R = b(al); g = pd.DataFrame(dict(s=Q.st, u=e["mid"], f=e["f"], l=e["lean"])).groupby("s").mean(); R["airports"] = len(g); R["better_than_guidance"], R["better_than_shifted"] = int((g.u < g.f).sum()), int((g.u < g.l).sum()); lo, hi = np.minimum(Q.lo, Q.mid), np.maximum(Q.hi80, Q.mid); R["inside"] = round(float(((Q.a >= lo) & (Q.a <= hi)).mean()), 4); R["width"] = round(float((hi - lo).mean()), 2)
    R["parts"] = {f"{'high' if h else 'low'} {l} days": b(((Q.hi == h) & (Q.lead == l)).values) for h in (1, 0) for l in (1, 2, 3) if ((Q.hi == h) & (Q.lead == l)).any()}; R["by_year"] = {int(y): b((Q.d.dt.year == y).values) for y in range(2021, 2027)}; R["since_v5"] = b((Q.d >= "2026-05-06").values); R["pass"] = bool(R["vs_guidance"][1] > 0 and R["vs_shifted"][1] > 0 and min(R["better_than_guidance"], R["better_than_shifted"]) >= 95 and .77 <= R["inside"] <= .83); R["by_airport"] = {s: [round(float(1 - z.u / z.f), 4), round(float(1 - z.u / z.l), 4)] for s, z in g.iterrows()}; OUT.with_name(f"ustemp{tag}.json").write_text(json.dumps(R, indent=1)); print(json.dumps({k: v for k, v in R.items() if k != "by_airport"}, indent=0))


ZONE = {5: "CT DC DE FL GA MA MD ME MI NC NH NJ NY OH PA RI SC VA VT WV IN KY".split(), 6: "AL AR IA IL KS LA MN MO MS ND NE OK SD TN TX WI".split(), 7: "AZ CO ID MT NM UT WY".split(), 8: "CA NV OR WA".split()}; ODD = dict(ELP=7, RAP=7, GLD=7, PNS=6, ECP=6, EVV=6, PAH=6, BWG=6, TRI=5, TYS=5, CHA=5, MQT=5)


def windows(folder="tmpf"):
    """Highs and lows inside the bulletin's own hours, from hourly readings. lst: 7 AM to 7 PM and 7 PM to 8 AM standard time; utc: 12 to 06 UTC and 00 to 18 UTC."""
    P = json.loads((D / "cpc/places.json").read_text()); off = {s: ODD.get(s) or next((k for k, v in ZONE.items() if P[s][3] in v), None) for s in P}; L = []
    for f in sorted((D / folder).glob("g*.csv")): x = pd.read_csv(f, na_values=["M"], comment="#", dtype={"station": str}); L.append(x[x.tmpf.notna()])
    x = pd.concat(L).drop_duplicates(["station", "valid"]); x["t"] = pd.to_datetime(x.valid); x["hh"] = x.t.dt.floor("h"); x = x[x.station.isin([s for s in off if off[s]])]; O = {}
    for v in ("lst", "utc"):
        for q in ("hi", "lo"):
            if v == "lst": t = x.t - pd.to_timedelta(x.station.map(off).astype(int), unit="h"); a, n = (7, 12) if q == "hi" else (-5, 13)
            else: t = x.t; a, n = (12, 18) if q == "hi" else (0, 18)
            u = t - pd.Timedelta(hours=a); h = (u - u.dt.normalize()).dt.total_seconds() / 3600; i = (h <= n).values; g = x[i].assign(d=u[i].dt.normalize()).groupby(["station", "d"]); r = g.tmpf.max() if q == "hi" else g.tmpf.min(); k = g.hh.nunique(); O[v, q] = r[k >= .8 * n].rename(q)
    return O


def attack():
    """The bulletin's own hours as the truth; for highs and for lows the version that makes the guidance look best."""
    O = windows(); A = pd.read_parquet(D / "ustemp.parquet", columns=["st", "d", "hi", "f"]); pick = {}
    for q, h in (("hi", 1), ("lo", 0)):
        z = A[A.hi == h]; e = {}
        for v in ("lst", "utc"): y = O[v, q].reindex(pd.MultiIndex.from_arrays([z.st, z.d])).values; e[v] = (y - z.f.values)
        both = np.isfinite(e["lst"]) & np.isfinite(e["utc"]); m = {v: float(np.abs(e[v][both]).mean()) for v in e}; pick[q] = min(m, key=m.get); print(q, "guidance misses", {v: round(m[v], 3) for v in m}, "lean", {v: round(float(e[v][both].mean()), 3) for v in e}, "rows", int(both.sum()), "->", pick[q])
    T = pd.read_parquet(D / "cpc/truth.parquet"); T["d"] = pd.to_datetime(T.d); W = pd.concat([O[pick[q], q] for q in ("hi", "lo")], axis=1).reset_index().rename(columns=dict(station="a")); old = T[T.d < "2020-01-01"]; T = pd.concat([old, W[W.d >= "2020-01-01"]], ignore_index=True); run(table(False, truth=T), "_attack")


BOOK = Path(__file__).resolve().parent.parent / "ledger/tempcalls"; LV = D / "live/nbs_all"


def hours():
    """The truth of the attack (the bulletin's own hours, 12 to 06 and 00 to 18 UTC) and the table built on it: what the live record uses."""
    O = windows(); W = pd.concat([O["utc", "hi"], O["utc", "lo"]], axis=1).reset_index().rename(columns=dict(station="a")); T = pd.read_parquet(D / "cpc/truth.parquet"); T["d"] = pd.to_datetime(T.d); T = pd.concat([T[(T.d < "2020-01-01") & T.a.isin(W.a.unique())], W[W.d >= "2020-01-01"]], ignore_index=True)[["a", "d", "hi", "lo"]]; T.to_parquet(D / "ustemp_truth.parquet"); table(False, truth=T).to_parquet(D / "ustemp_hours.parquet")


def fit():
    """The settings of Part AX on every finished day; frozen for the live record."""
    import joblib, lightgbm as lgb
    A = pd.read_parquet(D / "ustemp_hours.parquet"); A = A[A.e.notna() & (A.d <= "2026-12-20")]; M = {k: lgb.LGBMRegressor(**o, **BASE).fit(A[FE], A.e) for k, o in (("mid", dict(objective="l1", n_estimators=500)), ("lo", dict(objective="quantile", alpha=.1, n_estimators=300)), ("hi80", dict(objective="quantile", alpha=.9, n_estimators=300)))}; joblib.dump(dict(m=M, upto="2026-12-20", n=len(A)), D / "ustemp.joblib"); print("fitted", len(A))


def refresh():
    """Bulletins and official records since the stored files; the stored files are never touched."""
    import time, requests
    LV.mkdir(parents=True, exist_ok=True); H = {"User-Agent": "ResearchClient/1.0"}; now = pd.Timestamp.now("UTC").tz_localize(None); st = sorted({p.name.split("_")[0] for f in ("nbs", "nbs2") for p in (D / f).glob("*_2026.csv")}); n = bad = 0
    for a in st:
        p = LV / f"{a}_x.csv"
        if p.exists() and time.time() - p.stat().st_mtime < 7200: continue
        for k in range(3):
            try: r = requests.get("https://mesonet.agron.iastate.edu/cgi-bin/request/mos.py", params=dict(station="K" + a, model="NBS", sts=f"{now - pd.Timedelta(days=12):%Y-%m-%d}T00:00Z", ets=f"{now + pd.Timedelta(days=1):%Y-%m-%d}T00:00Z", format="csv"), headers=H, timeout=(15, 90))
            except requests.RequestException:      # the server drops connections when it is busy: wait, and leave it alone after four in a row
                bad += 1
                if bad >= 4: raise SystemExit(f"the weather site keeps dropping connections: {n} of {len(st)} bulletins fetched")
                time.sleep(60); continue
            bad = 0
            if r.status_code == 200 and r.text.count("\n") > 50: p.write_text(r.text); n += 1; break
            time.sleep(10 * (k + 1))
        time.sleep(4)
    (D / "live/tmpf_all").mkdir(exist_ok=True); s, e = now - pd.Timedelta(days=12), now + pd.Timedelta(days=1); g = 0
    for k in range(0, len(st), 16):
        q = [("station", a) for a in st[k:k + 16]] + [("data", "tmpf"), ("year1", s.year), ("month1", s.month), ("day1", s.day), ("year2", e.year), ("month2", e.month), ("day2", e.day), ("tz", "Etc/UTC"), ("format", "onlycomma"), ("latlon", "no"), ("missing", "M"), ("trace", "T"), ("direct", "no"), ("report_type", 3)]; r = requests.get("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py", params=q, headers=H, timeout=180)
        if r.status_code == 200 and len(r.content) > 10000: (D / f"live/tmpf_all/g{k // 16}.csv").write_bytes(r.content); g += 1
        time.sleep(3)
    T = live_truth(); print("bulletins fetched", n, "of", len(st), "| hourly groups", g, "| highs known to", str(T[T.hi.notna()].d.max())[:10])

def live_truth():
    """Finished highs and lows inside the bulletin's hours, newest readings first; the stored files are never touched."""
    T = pd.read_parquet(D / "ustemp_truth.parquet"); now = pd.Timestamp.now("UTC").tz_localize(None)
    if not list((D / "live/tmpf_all").glob("g*.csv")): return T
    O = windows("live/tmpf_all"); W = pd.concat([O["utc", "hi"], O["utc", "lo"]], axis=1).reset_index().rename(columns=dict(station="a")); W.loc[W.d + pd.Timedelta(hours=31) > now, "hi"] = np.nan; W.loc[W.d + pd.Timedelta(hours=19) > now, "lo"] = np.nan; W = W[W.d > now - pd.Timedelta(days=11)]; K = ["a", "d"]; return pd.concat([W, T], ignore_index=True).groupby(K, as_index=False)[["hi", "lo"]].first()


def rows(now=None):
    """The newest evening bulletin (19 UTC) for every airport, with our middle and 80% range."""
    import joblib
    now = pd.Timestamp.now("UTC").tz_localize(None) if now is None else now; M = joblib.load(D / "ustemp.joblib"); T = live_truth(); today = (now - pd.Timedelta(hours=5)).normalize(); T.loc[T.d >= today, ["hi", "lo"]] = np.nan; A = table(False, ("live/nbs_all", "nbs", "nbs2"), T); A = A[(A.iss == A.iss.max()) & (A.d > today)].copy()
    for k, m in M["m"].items(): A[k] = A.f + m.predict(A[FE])
    A["lo"], A["hi80"] = np.minimum(A.lo, A.mid), np.maximum(A.hi80, A.mid); A["lean"] = A.f + A.md28.fillna(0); return A


def call():
    import hashlib
    A = rows(); now = pd.Timestamp.now("UTC"); day = A.iss.max(); p = BOOK / f"{day:%Y-%m-%d}.json"
    if p.exists(): print("already sealed", p.name); return
    if now.tz_localize(None) - day > pd.Timedelta(hours=19 + 22): print("the newest bulletin is old:", day); return
    R = [dict(st=r.st, hi=int(r.hi), d=str(r.d)[:10], lead=int(r.lead), f=float(r.f), lean=round(float(r.lean), 1), mid=round(float(r.mid), 1), lo=round(float(r.lo), 1), hi80=round(float(r.hi80), 1)) for r in A.itertuples()]; BOOK.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(dict(sealed_utc=str(now)[:19], run=f"{day:%Y-%m-%d} 19 UTC", sha256=hashlib.sha256(json.dumps(R, sort_keys=True).encode()).hexdigest(), rows=R))); print("sealed", len(R), p.name)


if __name__ == "__main__":
    globals()[sys.argv[1]]()
