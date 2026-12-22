"""How high the sea gets at US tide stations: NOAA's guidance for its forecast offices (STOFS-2D-Global) and ours beside it (Claude, 2026-12-22; plan: plans/patterns.md, H6).

python -m augur.coast fetch | gauges | build | run | call | score       call seals tomorrow and the day after beside the official number; not for use in hurricanes"""
from __future__ import annotations
import gzip, hashlib, json, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "misses/tide"; OUT = Path(__file__).resolve().parents[1] / "research/patterns"; S3 = "https://noaa-gestofs-pds.s3.amazonaws.com"; API = "https://api.tidesandcurrents.noaa.gov"; UA = "ResearchClient/1.0"; BOOK = OUT.parents[1] / "ledger/coastcalls"


def get(u, lim=90):
    r = subprocess.run(["curl", "-s", "-f", "--retry", "2", "-m", str(lim), "-A", UA, u], capture_output=True); return r.stdout if r.returncode == 0 else b""


def fetch(a="2021-06-01", b=None):
    """The 00 UTC station messages, one small text file a day."""
    (D / "shef").mkdir(parents=True, exist_ok=True)
    def one(d):
        f = D / f"shef/{d:%Y%m%d}.gz"
        if f.exists(): return 0
        for n in ((f"stofs_2d_glo.{d:%Y%m%d}/stofs_2d_glo.t00z.points.cwl.shef", f"estofs.{d:%Y%m%d}/estofs.t00z.points.cwl.shef") if d >= pd.Timestamp("2023-01-08") else (f"estofs.{d:%Y%m%d}/estofs.t00z.points.cwl.shef", f"stofs_2d_glo.{d:%Y%m%d}/stofs_2d_glo.t00z.points.cwl.shef")):
            t = get(f"{S3}/{n}")
            if len(t) > 50000: f.write_bytes(gzip.compress(t, 5)); return 1
        return -1
    days = pd.date_range(a, b or pd.Timestamp.now("UTC").date())
    with ThreadPoolExecutor(3) as ex: r = [*ex.map(one, days)]
    print("days", len(days), "new", r.count(1), "missing", r.count(-1), [f"{d:%Y-%m-%d}" for d, k in zip(days, r) if k == -1][:12])


def gauges(a=2021, b=2026):
    """Verified hourly heights, one station and year at a time; flood levels too."""
    J = json.loads(get(f"{API}/mdapi/prod/webapi/stations.json?type=waterlevels")); st = pd.DataFrame([dict(id=s["id"], name=s["name"], state=s.get("state"), lat=s["lat"], lon=s["lng"], shef=s.get("shefcode")) for s in J["stations"] if s.get("shefcode") and not s.get("greatlakes")]); use = set()
    for f in sorted((D / "shef").glob("*.gz"))[::60]: use |= set(re.findall(rb"^\.E (\w+)", gzip.decompress(f.read_bytes()), re.M))
    st = st[st.shef.isin({u.decode() for u in use})]; print("stations with gauge and guidance", len(st), flush=True); (D / "obs").mkdir(exist_ok=True)
    def one(k):
        i, y = k; f = D / f"obs/{i}_{y}.csv"
        if f.exists() and f.stat().st_size: return 0
        t = get(f"{API}/api/prod/datagetter?product=hourly_height&application=ResearchClient&begin_date={y}0101&end_date={y}1231&datum=MLLW&station={i}&time_zone=gmt&units=english&format=csv", 120); time.sleep(.2); f.write_bytes(t if t.startswith(b"Date") else b"none"); return 1
    with ThreadPoolExecutor(3) as ex: r = [*ex.map(one, [(i, y) for i in st.id for y in range(a, b + 1)])]
    fl = {}
    for i in st.id:
        try: fl[i] = json.loads(get(f"{API}/mdapi/prod/webapi/stations/{i}/floodlevels.json")); time.sleep(.1)
        except ValueError: pass
    dt = {}
    for i in st.id:
        try: dt[i] = {q["name"]: q["value"] for q in json.loads(get(f"{API}/mdapi/prod/webapi/stations/{i}/datums.json?units=english"))["datums"]}; time.sleep(.1)
        except (ValueError, KeyError, TypeError): pass
    st["minor"] = [((fl.get(i) or {}).get("nos_minor") or (fl.get(i) or {}).get("nws_minor") or np.nan) for i in st.id]; st["mllw"] = [dt.get(i, {}).get("MLLW", np.nan) for i in st.id]; st["minor"] = st.minor.astype(float) - st.mllw.astype(float); st.to_parquet(D / "stations.parquet"); print("asked", sum(r), "flood levels", int(st.minor.notna().sum()), st.head(3).to_string())


def shef(b, keep):
    """Station -> hourly values from hour 0 (the message has half hours)."""
    o, cur, v = {}, None, []
    for l in b.decode("latin1").splitlines():
        if l.startswith(".E "):
            if cur: o[cur] = v
            w = l.split(None, 4); cur = w[1] if w[1] in keep and "DH0000" in l and "DIN30" in l and "HMIFC" in l else None; v = [q.strip() for q in l.split("DIN30/", 1)[1].split("/")] if cur else []
        elif l.startswith(".E") and cur: v += [q.strip() for q in l.split(None, 1)[1].split("/")] if len(l.split(None, 1)) > 1 else []
    if cur: o[cur] = v
    z = {}
    for k, v in o.items(): x = pd.to_numeric(pd.Series([q for q in v if q != ""][:160:2]), errors="coerce").to_numpy(np.float32); x[(x < -40) | (x > 60)] = np.nan; z[k] = np.pad(x, (0, max(0, 80 - len(x))), constant_values=np.nan)[:80]
    return z


def build():
    st = pd.read_parquet(D / "stations.parquet").drop_duplicates("shef").reset_index(drop=True); ix = {k: i for i, k in enumerate(st.shef)}; days = pd.date_range("2021-06-01", "2026-12-20"); F = np.full((len(days), len(st), 80), np.nan, np.float32)
    for i, d in enumerate(days):
        f = D / f"shef/{d:%Y%m%d}.gz"
        if f.exists():
            for k, v in shef(gzip.decompress(f.read_bytes()), ix).items(): F[i, ix[k]] = v
    hrs = pd.date_range("2021-05-01", "2026-12-31 23:00", freq="h"); O = np.full((len(hrs), len(st)), np.nan, np.float32); n = 0
    for i, s in enumerate(st.id):
        for y in range(2021, 2027):
            f = D / f"obs/{s}_{y}.csv"
            if not f.exists() or f.stat().st_size < 200: continue
            q = pd.read_csv(f, skipinitialspace=True); q.columns = [c.strip() for c in q.columns]; t = pd.to_datetime(q["Date Time"]); j = hrs.get_indexer(t); v = pd.to_numeric(q["Water Level"], errors="coerce").to_numpy(np.float32); O[j[j >= 0], i] = v[j >= 0]; n += int(np.isfinite(v).sum())
    np.savez(D / "arrays.npz", F=F, O=O); print("forecast runs", int(np.isfinite(F).any((1, 2)).sum()), "gauge hours", n, "stations with both", int((np.isfinite(F).any((0, 2)) & np.isfinite(O).any(0)).sum()))


def table(live=None):
    st = pd.read_parquet(D / "stations.parquet").drop_duplicates("shef").reset_index(drop=True)
    if live: F, O, days = live; first = days[0]
    else: z = np.load(D / "arrays.npz"); F, O = z["F"], z["O"]; days = pd.date_range("2021-06-01", "2026-12-20"); first = pd.Timestamp("2021-05-01")
    h0 = (days - first).days.values * 24; nd, ns = F.shape[:2]
    A = np.full((nd, ns, 80), np.nan, np.float32)
    for i in range(nd): q = O[h0[i]:h0[i] + 80].T; A[i, :, :q.shape[1]] = q
    E = A - F; day = lambda X, a, b: np.where(np.isfinite(X[:, :, a:b]).sum(2) >= b - a - 1, np.nanmax(np.where(np.isfinite(X[:, :, a:b]), X[:, :, a:b], -99), 2), np.nan); sh = lambda X, k: np.concatenate([np.full((k,) + X.shape[1:], np.nan, np.float32), X[:-k]])
    past = np.stack([sh(np.nanmean(E[:, :, 24 - w:24], 2), 1) for w in (24, 12, 6, 3)], 2)      # yesterday's run against the gauge, all over by hour 0 of today
    prev = np.concatenate([np.full((1, ns, 80), np.nan, np.float32), F[:-1]]); g0 = O[np.clip(h0 - 1, 0, None)] - np.where(np.isfinite(prev[:, :, 23]), prev[:, :, 23], np.nan); lastobs = O[np.clip(h0 - 1, 0, None)]; L = []
    for k in (1, 2, 3):
        a, b = 24 * k - 18, 24 * k + 7; f, o = day(F, a, b), day(A, a, b); e = pd.DataFrame(o - f).shift(k + 1)      # window k of the run k+1 days ago ended before hour 0 of today
        X = dict(f=f, a=o, low=np.nanmin(F[:, :, a:b], 2), at=np.nanargmax(np.where(np.isfinite(F[:, :, a:b]), F[:, :, a:b], -99), 2), e1=e.values, e7=e.rolling(7, min_periods=3).mean().values, e28=e.rolling(28, min_periods=10).median().values, s28=e.rolling(28, min_periods=10).std().values, m28=e.abs().rolling(28, min_periods=10).mean().values, p24=past[:, :, 0], p12=past[:, :, 1], p6=past[:, :, 2], p3=past[:, :, 3], p24b=sh(past[:, :, 0], 1), p24c=sh(past[:, :, 0], 2), last=g0, first=lastobs - F[:, :, 0], change=f - (day(prev, a + 24, b + 24) if b + 24 <= 80 else np.full_like(f, np.nan)), mean=np.nanmean(F[:, :, a:b], 2), avg28=pd.DataFrame(np.nanmean(F[:, :, :24], 2)).rolling(28, min_periods=10).mean().values)
        T = pd.DataFrame({c: v.ravel().astype(np.float32) for c, v in X.items()}); T["d"] = np.repeat(days, ns); T["s"] = np.tile(np.arange(ns), nd); T["h"] = k; L.append(T)
    T = pd.concat(L, ignore_index=True); T = T[T.f.notna()]; T["range"] = T.f - T.low; T["above"] = T["mean"] - T.avg28; T["month"] = T.d.dt.month; T["lat"], T["lon"], T["minor"] = st.lat.values[T.s], st.lon.values[T.s], st.minor.values[T.s]; T["e"] = T.a - T.f
    if live: return T
    T.to_parquet(D / "table.parquet"); print("rows", len(T), "scored", int(T.e.notna().sum()), "newest truth", T.d[T.e.notna()].max()); return T


FE = ["f", "range", "at", "above", "e1", "e7", "e28", "s28", "m28", "p24", "p12", "p6", "p3", "p24b", "p24c", "last", "first", "change", "h", "month", "lat", "lon"]


def ratio(Q, a, b):
    """Mean over stations of each station's own gain, 95% range by whole weeks."""
    w = Q.d.dt.to_period("W").astype(str); c, _ = pd.factorize(w); s, _ = pd.factorize(Q.s); W, S = c.max() + 1, s.max() + 1; A, B = np.zeros((W, S)), np.zeros((W, S)); np.add.at(A, (c, s), (Q[a] - Q.a).abs().values); np.add.at(B, (c, s), (Q[b] - Q.a).abs().values); g = lambda i: float(np.mean(1 - A[i].sum(0) / np.maximum(B[i].sum(0), 1e-9))); rng = np.random.default_rng(5); r = [g(rng.integers(0, W, W)) for _ in range(500)]; k = 1 - A.sum(0) / B.sum(0)
    return [round(v, 4) for v in (g(np.arange(W)), *np.percentile(r, [2.5, 97.5]))], round(float((k > 0).mean()), 3)


def run():
    import lightgbm as lgb
    T = pd.read_parquet(D / "table.parquet"); T = T[T.e.notna() & (T.e.abs() < 15)]; n = T.groupby("s").d.transform("nunique"); T = T[n >= 400]; P = []; st = pd.read_parquet(D / "stations.parquet").drop_duplicates("shef").reset_index(drop=True); size = T.groupby("s").e.apply(lambda v: v.abs().median())
    for a in pd.date_range("2023-01-01", "2026-12-31", freq="6MS"):
        A = T[T.d < a - pd.Timedelta(days=5)]; B = T[(T.d >= a) & (T.d < a + pd.DateOffset(months=6))]
        if not len(B): continue
        m = lgb.LGBMRegressor(objective="l1", n_estimators=500, learning_rate=.05, num_leaves=63, min_child_samples=300, subsample=.7, subsample_freq=1, colsample_bytree=.6, reg_lambda=10, n_jobs=2, verbose=-1, seed=7).fit(A[FE], A.e.clip(-3, 3)); P.append(B.assign(ours=B.f + m.predict(B[FE]))); print(str(a)[:10], len(A), len(B), flush=True)
    Q = pd.concat(P); Q["official"] = Q.f; Q["less its lean"] = Q.f + Q.e28.fillna(0); Q["less yesterday"] = Q.f + Q.p24.fillna(0); Q.to_parquet(D / "scored.parquet"); R = {}
    for h, q in Q.groupby("h"):
        r = dict(n=len(q), stations=int(q.s.nunique()), miss_ft={k: round(float((q[k] - q.a).abs().mean()), 3) for k in ("ours", "official", "less its lean", "less yesterday")}, closer={}, within_half_foot={k: round(float(((q[k] - q.a).abs() <= .5).mean()), 4) for k in ("ours", "official", "less its lean")})
        for k in ("official", "less its lean", "less yesterday"): g, st_ = ratio(q, "ours", k); r["closer"][k] = g; r.setdefault("stations closer", {})[k] = st_
        r["pass"] = all(v[1] > 0 for v in r["closer"].values()) and min(r["stations closer"].values()) >= 2 / 3; fl = q[(q.a >= q.minor) & q.minor.notna()]; r["water over the minor flood level"] = dict(n=len(fl), miss_ft={k: round(float((fl[k] - fl.a).abs().mean()), 3) for k in ("ours", "official", "less its lean")}, seen_coming={k: round(float((fl[k] >= fl.minor).mean()), 3) for k in ("ours", "official", "less its lean")}); nf = q[(q.a < q.minor) & q.minor.notna()]; r["false alarms a thousand days"] = {k: round(1000 * float((nf[k] >= nf.minor).mean()), 2) for k in ("ours", "official", "less its lean")}; r["years"] = {int(y): round(float(1 - (z.ours - z.a).abs().mean() / (z.f - z.a).abs().mean()), 4) for y, z in q.groupby(q.d.dt.year)}; R[int(h)] = r; print(h, json.dumps(r), flush=True)
    q = Q[(Q.h == 2) & (Q.a >= Q.minor)].assign(g=lambda z: (z.f - z.a).abs() - (z.ours - z.a).abs()); nm = lambda z: [[st.name[int(r.s)] + ", " + str(st.state[int(r.s)]), str(r.d)[:10], round(float(r.f), 2), round(float(r.ours), 2), round(float(r.a), 2), round(float(r.minor), 2)] for r in z.itertuples()]; R["best floods, 2 days ahead"] = nm(q.nlargest(14, "g")); R["worst floods, 2 days ahead"] = nm(q.nsmallest(8, "g")); OUT.mkdir(exist_ok=True); (OUT / "coast.json").write_text(json.dumps(R, indent=1)); print(json.dumps(R["best floods, 2 days ahead"]), json.dumps(R["worst floods, 2 days ahead"]))


def recent(n=45):
    """The last weeks of messages and gauge readings (verified where there, else the preliminary six-minute ones on the hour)."""
    t = pd.Timestamp.now("UTC").tz_localize(None); days = pd.date_range(t.normalize() - pd.Timedelta(days=n), t.normalize()); fetch(f"{days[0]:%Y-%m-%d}", f"{days[-1]:%Y-%m-%d}"); st = pd.read_parquet(D / "stations.parquet").drop_duplicates("shef").reset_index(drop=True); ix = {k: i for i, k in enumerate(st.shef)}
    F = np.full((len(days), len(st), 80), np.nan, np.float32)
    for i, d in enumerate(days):
        f = D / f"shef/{d:%Y%m%d}.gz"
        if f.exists():
            for k, v in shef(gzip.decompress(f.read_bytes()), ix).items(): F[i, ix[k]] = v
    use = sorted(pd.read_parquet(D / "scored.parquet", columns=["s"]).s.unique()); (D / "live").mkdir(exist_ok=True)
    def one(s, a, b, k):
        f = D / f"live/{st.id[s]}_{k}.csv"
        if not (f.exists() and time.time() - f.stat().st_mtime < 3 * 3600): f.write_bytes(get(f"{API}/api/prod/datagetter?product=water_level&application=ResearchClient&begin_date={a:%Y%m%d}&end_date={b:%Y%m%d}&datum=MLLW&station={st.id[s]}&time_zone=gmt&units=english&interval=h&format=csv", 60)); time.sleep(.15)
        return f
    hrs = pd.date_range(days[0], periods=24 * len(days) + 80, freq="h"); O = np.full((len(hrs), len(st)), np.nan, np.float32); cut = days[-1] - pd.Timedelta(days=29)
    with ThreadPoolExecutor(3) as ex: files = [(s, f) for s, f in zip(list(use) * 2, ex.map(lambda q: one(*q), [(s, days[0], cut, "a") for s in use] + [(s, cut, days[-1], "b") for s in use]))]
    for s, f in files:
        if f.stat().st_size < 200 or not f.read_bytes().startswith(b"Date"): continue
        q = pd.read_csv(f, skipinitialspace=True); q.columns = [c.strip() for c in q.columns]; t_ = pd.to_datetime(q["Date Time"]); v = pd.to_numeric(q["Water Level"], errors="coerce"); k = t_.dt.minute == 0; j = hrs.get_indexer(t_[k]); O[j[j >= 0], s] = v[k].to_numpy(np.float32)[j >= 0]
    return st, days, F, O


def call():
    """Seal the highest water of the next two days that have not begun. The gauge is used up to 00 UTC only, as in the test."""
    import joblib, lightgbm as lgb
    st, days, F, O = recent(); day = days[-1]; out = BOOK / f"{day:%Y-%m-%d}.json"
    if out.exists(): print("nothing new: sealed already", out.name); return
    if not np.isfinite(F[-1]).any(): print("nothing new: today's official message is not out"); return
    T = table((F, np.where(np.arange(len(O))[:, None] < 24 * (len(days) - 1), O, np.nan), days)); now = pd.Timestamp.now("UTC").tz_localize(None); use = set(pd.read_parquet(D / "scored.parquet", columns=["s"]).s.unique()); T = T[(T.d == day) & T.s.isin(use) & T.e28.notna()]; T = T[T.d + pd.to_timedelta(24 * T.h - 18, unit="h") > now]; p = D / f"model_{now:%Y-%m}.joblib"
    if p.exists(): M = joblib.load(p)
    else:
        A = pd.read_parquet(D / "table.parquet"); A = A[A.e.notna() & (A.e.abs() < 15) & A.s.isin(use)]; B = dict(learning_rate=.05, num_leaves=63, min_child_samples=300, subsample=.7, subsample_freq=1, colsample_bytree=.6, reg_lambda=10, n_jobs=2, verbose=-1, seed=7); M = {k: lgb.LGBMRegressor(**o, **B).fit(A[FE], A.e.clip(-3, 3)) for k, o in (("ours", dict(objective="l1", n_estimators=500)), ("lo", dict(objective="quantile", alpha=.1, n_estimators=250)), ("hi", dict(objective="quantile", alpha=.9, n_estimators=250)))}; joblib.dump(M, p)
    if T.empty: print("nothing new: the days have begun"); return
    for k, m in M.items(): T[k] = T.f + m.predict(T[FE])
    T["lean_free"] = T.f + T.e28; T["lo"], T["hi"] = np.minimum(T.lo, T.ours), np.maximum(T.hi, T.ours)
    R = [dict(station=st.id[int(r.s)], name=st.name[int(r.s)], state=st.state[int(r.s)], start=str(r.d + pd.Timedelta(hours=24 * int(r.h) - 18)), h=int(r.h), official=round(float(r.f), 2), lean_free=round(float(r.lean_free), 2), ours=round(float(r.ours), 2), lo=round(float(r.lo), 2), hi=round(float(r.hi), 2), minor_flood=None if np.isnan(r.minor) else round(float(r.minor), 2)) for r in T.itertuples()]
    BOOK.mkdir(parents=True, exist_ok=True); h = hashlib.sha256(json.dumps(R, sort_keys=True).encode()).hexdigest(); out.write_text(json.dumps(dict(sealed_utc=str(now)[:19], unit="feet above MLLW, highest hourly level of the 24 hours from start", rows=R, sha256=h))); print("sealed", len(R), "at", T.s.nunique(), "stations", out.name, h[:12], "| over the minor flood level by ours:", sum(r["minor_flood"] is not None and r["ours"] >= r["minor_flood"] for r in R))


def score():
    L = [dict(q, sealed=json.loads(p.read_text())["sealed_utc"]) for p in sorted(BOOK.glob("*.json")) for q in json.loads(p.read_text())["rows"]] if BOOK.exists() else []
    if not L: print("nothing sealed yet"); return None
    st, days, F, O = recent(); X = pd.DataFrame(L); X["t"] = pd.to_datetime(X.start); ix = {k: i for i, k in enumerate(st.id)}; now = pd.Timestamp.now("UTC").tz_localize(None); X = X[(X.t + pd.Timedelta(hours=25) < now) & (X.t >= days[0])]; X["a"] = [(lambda w: float(np.nanmax(w)) if np.isfinite(w).sum() >= 24 else np.nan)(O[int((t - days[0]) / pd.Timedelta(hours=1)):][:25, ix[s]]) for s, t in zip(X.station, X.t)]; X = X[X.a.notna()]
    if X.empty: print("sealed, but none of it is over yet"); return None
    for h, q in X.groupby("h"): print("day", h, "n", len(q), "miss ft: ours", round((q.ours - q.a).abs().mean(), 3), "official", round((q.official - q.a).abs().mean(), 3), "lean-free", round((q.lean_free - q.a).abs().mean(), 3), "inside the 80% range", round(q.a.between(q.lo, q.hi).mean(), 3))
    return X


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
