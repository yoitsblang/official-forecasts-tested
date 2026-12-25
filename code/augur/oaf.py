"""Aftershocks: a model against the official US forecasts.  Plan: research/aftershock/PLAN.md

  python -m augur.oaf panel      earlier US sequences, 2000 to 2024
  python -m augur.oaf dev        practice: train to 2016, judge 2017 to 2023
  python -m augur.oaf official   the published forecasts as a table; twin: is our copy of the method the same thing?
  python -m augur.oaf exam       the one look at 2025 and 2026
"""
import json, re, sys, glob
from pathlib import Path
from .paths import DATA
import numpy as np, pandas as pd

D = DATA / "oaf"
OUT = Path(__file__).resolve().parents[1] / "research/aftershock"
WAIT = [0.014, 0.25, 1, 3, 7, 14, 30]
SPAN = [1, 7, 30, 365]
MAGS = [3, 4, 5, 6]
LOCK = pd.Timestamp("2025-01-01")
radius = lambda m: np.maximum(10., 10 ** (-2.44 + .59 * np.asarray(m, float)))          # km, the agency's circle


def km(a1, o1, a2, o2):
    a1, o1, a2, o2 = (np.radians(x) for x in (a1, o1, a2, o2)); h = np.sin((a2 - a1) / 2) ** 2 + np.cos(a1) * np.cos(a2) * np.sin((o2 - o1) / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))


def catalog(end=LOCK):
    Q = []
    for p in sorted(glob.glob(str(D / "cat/*.csv"))):
        q = pd.read_csv(p, usecols=["time", "latitude", "longitude", "depth", "mag", "id"]); q["box"] = Path(p).name.split("_")[0].replace("alaska2", "alaska"); Q.append(q)
    c = pd.concat(Q, ignore_index=True).drop_duplicates("id"); c["time"] = pd.to_datetime(c.time, format="ISO8601").dt.tz_localize(None); c = c[c.time < end].sort_values("time").reset_index(drop=True)
    c["d"] = (c.time - pd.Timestamp("2000-01-01")) / pd.Timedelta(days=1); return c


def generic():
    """The agency's own starting values by place, read from its published files (no outcomes in them)."""
    G = []
    for p in glob.glob(str(D / "fc/*_data.json")):
        j = json.loads(Path(p).read_text(encoding="utf8")); g = j["parameters"].get("generic_params"); m = j["mainshock"]
        if g: G.append(dict(lat=m["mainshock_lat"], lon=m["mainshock_lon"], depth=m["mainshock_depth"], mag=m["mainshock_mag"], regime=j["parameters"].get("generic_regime"), a=g["aValue_mean"], s=g["aValue_sigma"], b=g["bValue"], p=g["pValue"], c=g["cValue"], s0=g.get("aValue_sigma0"), s1=g.get("aValue_sigma1")))
    return pd.DataFrame(G)


def law(a, b, p, c, m, M, t0, t1):
    """Textbook expected number of quakes of size M or more between t0 and t1 days after a quake of size m."""
    return 10 ** (a + b * (m - M)) * (((t0 + c) ** (1 - p) - (t1 + c) ** (1 - p)) / (p - 1))


def onland(lat, lon, box):
    """Contiguous US without the sea off its west coast (good enough for: does the network see magnitude 3?)."""
    return (box == "conus") & (lon > np.where(lat > 40.3, -124.6, np.where(lat > 34.4, -124.6 + (40.3 - lat) * .62, -120.9)))


def floor(lat, lon, box): return np.where(onland(lat, lon, box), 3, np.where(np.isin(box, ["conus", "alaska", "hawaii", "caribbean"]), 4, 5))


def mains(c, first=2000.):
    """Quakes that would get a forecast: 4 or more in the contiguous US, 5 or more elsewhere, not an aftershock of a bigger one."""
    big = np.where(c.box == "conus", 3.95, 4.95); m = c[(c.mag >= big) & (c.d >= first)].copy(); C = c[c.mag >= 3.95]; keep = []
    ct, cla, clo, cm = C.d.values, C.latitude.values, C.longitude.values, C.mag.values
    for t, la, lo, mg in zip(m.d, m.latitude, m.longitude, m.mag):
        i, j = np.searchsorted(ct, [t - 365, t]); r = km(la, lo, cla[i:j], clo[i:j]); keep.append(not np.any((cm[i:j] >= mg) & (r <= 2 * radius(cm[i:j]) + 5) & (t - ct[i:j] <= np.where(cm[i:j] >= 6, 365, 30))))
    return m[np.array(keep)].reset_index(drop=True)


def before(c, la, lo, t, mg, dep):
    """What was known of the place before the quake."""
    i, j = np.searchsorted(c.d.values, [t - 3650, t]); q = c.iloc[i:j]; near = np.abs(q.latitude.values - la) < 1.2; q = q[near]; r = km(la, lo, q.latitude.values, q.longitude.values); M = q.mag.values; age = t - q.d.values; yrs = min(3650., t) / 365.25
    f = {}
    for R in (25, 100):
        for m in (3, 4): f[f"rate{m}_{R}"] = np.log(((r <= R) & (M >= m - .05)).sum() / yrs + .05)
    f["swarm3"] = np.log1p(((r <= 15) & (age <= 30) & (M >= 2.95)).sum()); f["swarm4"] = np.log1p(((r <= 30) & (age <= 30) & (M >= 3.95)).sum())
    return f


def past(P, k):
    """How rich in aftershocks earlier main quakes nearby were, against the textbook, at the time of main quake k. P: sorted table with d, lat, lon, depth, o3, e3, o4, e4 (first 30 days)."""
    q = P[P.d < P.d.iat[k] - 31]; r = km(P.lat.iat[k], P.lon.iat[k], q.lat.values, q.lon.values); w = np.exp(-r / 100) * np.exp(-np.abs(np.log((q.depth.values + 10) / (P.depth.iat[k] + 10)))); w = np.where(r < 500, w, 0)
    return {f"rich{m}": np.log(((w * q[f"o{m}"].values).sum() + 1) / ((w * q[f"e{m}"].values).sum() + 1)) for m in (3, 4)} | {"known": np.log1p(w.sum())}


def nearest(m, G):
    """The agency's starting values for a place: those of the nearest quake that got a forecast, same depth class first."""
    r = km(m.latitude.values[:, None], m.longitude.values[:, None], G.lat.values[None], G.lon.values[None]) + 300 * (np.abs(np.log((m.depth.values.clip(1)[:, None] + 15) / (G.depth.values.clip(1)[None] + 15))) > .8)
    return G.iloc[r.argmin(1)][["a", "s", "b", "p", "c", "regime"]].reset_index(drop=True)


def rows(m, c, g):
    """One row per main quake, waiting time, span and size."""
    out = []; ct = c.d.values
    for k, q in m.iterrows():
        i, j = np.searchsorted(ct, [q.d, q.d + 400]); z = c.iloc[i:j]; R = float(radius(q.mag)); near = (km(q.latitude, q.longitude, z.latitude.values, z.longitude.values) <= R) & (z.id.values != q.id); zt, zm = z.d.values[near] - q.d, z.mag.values[near]; A = g.iloc[k]
        for w in WAIT:
            seen = zt <= w
            if seen.any() and zm[seen].max() > q.mag: break
            base = dict(k=k, w=w, **{f"n{M}": int((zm[seen] >= M - .05).sum()) for M in (3, 4, 5)}, top=float(q.mag - zm[seen].max()) if seen.any() else 4., **{f"late{M}": int((zm[seen & (zt > w / 2)] >= M - .05).sum()) for M in (3, 4)}, **{f"x{M}": law(A.a, A.b, A.p, A.c, q.mag, M, 0, w) for M in (3, 4)})
            for s in SPAN:
                win = (zt > w) & (zt <= w + s)
                for M in MAGS: out.append({**base, "s": s, "M": M, "y": int((zm[win] >= M - .05).sum()), "e": law(A.a, A.b, A.p, A.c, q.mag, M, w, w + s)})
    return pd.DataFrame(out)


def panel():
    c = catalog(); G = generic(); print("catalog", len(c), "generic", len(G), flush=True); m = mains(c, 365.); g = nearest(m, G); print("main quakes", len(m), m.box.value_counts().to_dict(), flush=True)
    r = rows(m, c, g); f = pd.DataFrame([before(c, *v) for v in m[["latitude", "longitude", "d", "mag", "depth"]].values])
    P = pd.DataFrame(dict(d=m.d, lat=m.latitude, lon=m.longitude, depth=m.depth.clip(0))); first = r[(r.w == WAIT[0]) & (r.s == 30)]
    for M in (3, 4): t = first[first.M == M].set_index("k"); P[f"o{M}"] = t.y.reindex(P.index).fillna(0); P[f"e{M}"] = t.e.reindex(P.index).fillna(0)
    f = pd.concat([f, pd.DataFrame([past(P, k) for k in range(len(P))])], axis=1); f["m"] = m.mag; f["depth"] = m.depth.clip(0); f["box"] = m.box; f["floor"] = floor(m.latitude.values, m.longitude.values, m.box.values); f["time"] = m.time; f["lat"] = m.latitude; f["lon"] = m.longitude; f["a"] = g.a; f["sig"] = g.s; f["b"] = g.b; f["pp"] = g.p; f["cc"] = g.c
    f.to_parquet(D / "mains.parquet"); r.to_parquet(D / "rows.parquet"); print("rows", len(r), "|", r[r.w == .014].groupby(["s", "M"]).y.agg(["mean", lambda v: (v > 0).mean()]).round(4).to_string())


def bayes(e, n, x, sig, two=True):
    """The agency's way: starting value a uncertain by sig, corrected by the count n so far (x expected). Chance of at least one and expected count."""
    da = np.linspace(-3, 3, 61)[None] * np.asarray(sig, float)[:, None]; k = 10 ** da; pr = np.exp(-.5 * np.linspace(-3, 3, 61) ** 2)[None]
    lam = np.asarray(x, float)[:, None] * k; ll = np.asarray(n, float)[:, None] * np.log(lam + 1e-12) - lam; w = pr * np.exp(ll - ll.max(1, keepdims=True)); w /= w.sum(1, keepdims=True); L = np.asarray(e, float)[:, None] * k
    return (w * -np.expm1(-L)).sum(1), (w * L).sum(1)


NUM = "m depth floor w s M dM le lx rel n3 n4 n5 rate3_25 rate3_100 rate4_25 rate4_100 swarm3 swarm4 rich3 rich4 known a sig lpb".split()          # only what the official file itself shows about the sequence so far, so no hindsight
logit = lambda p: np.log(p / (1 - p))


def table(r, f):
    """Rows with everything the model may see; only sizes the network can see."""
    z = r.merge(f.reset_index(drop=True), left_on="k", right_index=True, how="left", suffixes=("", "_f")); z = z[z.M >= z.floor].copy(); z["dM"] = z.m - z.M; z["le"] = np.log(z.e); lo = z.floor.clip(upper=4)
    n = np.where(z.floor == 3, z.n3, np.where(z.floor == 4, z.n4, z.n5)); x = np.where(z.floor == 3, z.x3, np.where(z.floor == 4, z.x4, z.x4 * .1)); z["lx"] = np.log(x + 1e-3); z["rel"] = np.log((n + .5) / (x + .5)); z["pb"], z["cb"] = bayes(z.e, n, x, z.sig); z["pb"] = z.pb.clip(1e-5, 1 - 1e-5); z["lpb"] = logit(z.pb); z["hit"] = (z.y > 0).astype(int)
    nl = np.where(z.floor == 3, z.late3, z.late4); z["fade"] = np.log((nl + .5) / (n + 1)); early = z.w.values < .1      # at 20 minutes the live count is not clean yet: nobody gets it
    e0 = z.pb.copy(); g0, _ = bayes(z.e, np.zeros(len(z)), np.zeros(len(z)), z.sig); z["pb"] = np.where(early, g0.clip(1e-5, 1 - 1e-5), e0); z["lpb"] = logit(z.pb)
    for q in ("n3", "n4", "n5", "rel", "top", "fade", "lx"): z[q] = np.where(early, np.nan, z[q].astype(float))
    z["we"] = 1 / z.groupby("k").k.transform("size"); return z


PAR = dict(objective="binary", learning_rate=.03, num_leaves=15, min_child_samples=400, feature_fraction=.5, bagging_fraction=.7, bagging_freq=1, lambda_l2=30, num_threads=2, verbosity=-1)


def fit(z, rounds=300, seeds=3):
    import lightgbm as lgb
    return [lgb.train({**PAR, "seed": i, "monotone_constraints": [1 if c in ("le", "lpb", "dM", "s") else 0 for c in NUM]}, lgb.Dataset(z[NUM], z.hit, weight=z.we * len(z) / z.we.sum(), init_score=z.lpb), rounds) for i in range(seeds)]


def say(M, z): return 1 / (1 + np.exp(-(z.lpb.values + np.mean([q.predict(z[NUM], raw_score=True) for q in M], axis=0))))


loss = lambda y, p: -(y * np.log(p) + (1 - y) * np.log(1 - p))


def compare(z, a, b, n=1000, seed=5):
    """How much less log loss a has than b, in percent; range by redrawing quakes."""
    g = pd.DataFrame(dict(k=z.k.values, a=loss(z.hit.values, a), b=loss(z.hit.values, b))).groupby("k").mean(); rng = np.random.default_rng(seed); A, B = g.a.values, g.b.values; i = rng.integers(0, len(g), (n, len(g))); v = 100 * (1 - A[i].mean(1) / B[i].mean(1))
    return [round(float(100 * (1 - A.mean() / B.mean())), 1), round(float(np.quantile(v, .025)), 1), round(float(np.quantile(v, .975)), 1)]


def steps(z, p, cut=(0, .01, .03, .1, .3, .6, 1.01)):
    t = z.assign(p=p, bin=pd.cut(p, cut, right=False)); return t.groupby("bin", observed=True).agg(n=("hit", "size"), quakes=("k", "nunique"), said=("p", "mean"), came=("hit", "mean")).round(4)


DEEP = 70


def repaired(z, shift, k):
    """The simple repair: fewer aftershocks for quakes deeper than 70 km (shift, in powers of ten), and the everyday rate of the place on top (k)."""
    f = 10 ** np.where(z.depth >= DEEP, shift, 0.); day = np.exp(np.where(z.floor == 3, z.rate3_25, z.rate4_25)) / 365.25 * 10. ** (np.where(z.floor == 3, 3, 4) - z.M); early = z.w < .1
    n = np.where(early, 0, np.where(z.floor == 3, z.n3, np.where(z.floor == 4, z.n4, z.n5))); x = np.where(early, 0, np.where(z.floor == 3, z.x3, np.where(z.floor == 4, z.x4, z.x4 * .1)))
    p, _ = bayes(z.e * f, n, x * f, z.sig); return np.clip(1 - (1 - p) * np.exp(-k * day * z.s), 1e-5, 1 - 1e-5)


def fit_repair(z):
    """Two numbers, one after the other: first the everyday rate on shallow quakes, then the shift on deep ones."""
    sh, dp = z[z.depth < DEEP].iloc[::3], z[z.depth >= DEEP]; score = lambda t, a, k: float((loss(t.hit, repaired(t, a, k)) * t.we).sum())
    k = min((0, .1, .2, .35, .5, .75, 1), key=lambda k: score(sh, 0, k)); return float(min(np.arange(-2.5, .01, .25), key=lambda a: score(dp, a, k))), k


def dev(split="2017-01-01"):
    z = table(pd.read_parquet(D / "rows.parquet"), pd.read_parquet(D / "mains.parquet")); T = pd.Timestamp(split); tr, te = z[z.time < T - pd.Timedelta(days=366)], z[(z.time >= T) & (z.time < pd.Timestamp("2023-12-01"))]
    M = fit(tr); p = say(M, te); print("train", tr.k.nunique(), "judge", te.k.nunique()); print("all: ours against the textbook with update", compare(te, p, te.pb.values)); q = fit_repair(tr); R = repaired(te, *q); print("repair (powers of ten for deep, everyday rate):", q, "against the textbook", compare(te, R, te.pb.values), "ours against the repair", compare(te, p, R))
    for nm, g in (("deep", te.depth >= DEEP), ("shallow", te.depth < DEEP)): g = g.values; print(nm, te[g].k.nunique(), "ours", compare(te[g], p[g], te.pb.values[g]), "repair", compare(te[g], R[g], te.pb.values[g]), "said, repair, ours, came", *(round(float(np.average(v[g], weights=te.we.values[g])), 4) for v in (te.pb.values, R, p, te.hit.values)))
    for c in ("w", "s", "M", "box"):
        for v, q in te.groupby(c): i = te[c].values == v; print(c, v, q.k.nunique(), round(q.hit.mean(), 4), compare(q, p[i], q.pb.values))
    print(steps(te, te.pb.values).to_string()); print(steps(te, p).to_string()); im = pd.Series(np.mean([q.feature_importance("gain") for q in M], 0), NUM).sort_values(ascending=False); print((im / im.sum()).round(3).head(14).to_dict())


def inbox(la, lo):
    from .oafget import BOX
    for k, (a, b, c, d, _) in BOX.items():
        if a <= la <= b and c <= lo <= d: return k.replace("alaska2", "alaska")
    return "world"


def official(full=False):
    """The published numbers, one row per quake, version, span and size. No outcomes here. full: with the forecasts that were taken out of the archive."""
    R, live = [], {}
    for p in sorted(glob.glob(str(D / "fc/*_*.json"))) + (sorted(glob.glob(str(D / "fcdel/*_*.json"))) if full else []):
        if p.endswith("_data.json"): continue
        FC, DET = ("fcdel", "deldetail") if "fcdel" in p else ("fc", "detail")
        i = Path(p).stem.rsplit("_", 1)[0]; j = json.loads(re.sub(r"\},\s*\]", "}]", Path(p).read_text(encoding="utf8"))); e = json.loads((D / f"{DET}/{i}.json").read_text(encoding="utf8")); t0 = e["properties"]["time"]; lo, la, dep = e["geometry"]["coordinates"]; q = j["model"]["parameters"]; n = {int(o["magnitude"]): o["count"] for o in j.get("observations") or []}
        if i not in live:
            g = glob.glob(str(D / f"{FC}/{i}_*_data.json")); h = json.loads(Path(g[0]).read_text(encoding="utf8")) if g else {}; live[i] = (h.get("mainshock", {}).get("mainshock_depth", dep), h.get("parameters", {}).get("generic_params") or {}, h.get("parameters", {}).get("generic_regime"))
        dep, gp, reg = live[i]
        b = dict(id=i, t0=t0, regime=reg, a0=gp.get("aValue_mean"), sig=gp.get("aValue_sigma"), made=j["creationTime"], template=j.get("template"), model=j["model"]["name"], lat=la, lon=lo, depth=max(dep or 0, 0), mag=e["properties"]["mag"], m=q.get("magMain", e["properties"]["mag"]), clat=q.get("regionCenterLat"), clon=q.get("regionCenterLon"), R=q.get("regionRadius"), a_now=q.get("a"), b=q.get("b"), p=q.get("p"), c=q.get("c"), n3=n.get(3), n4=n.get(4), n5=n.get(5), box=inbox(la, lo))
        for f in j["forecast"]:
            s = round((f["timeEnd"] - f["timeStart"]) / 864e5)
            for x in f["bins"]: R.append({**b, "start": f["timeStart"], "end": f["timeEnd"], "s": s, "M": int(round(x["magnitude"])), "po": x["probability"], "med": x.get("median"), "lo": x["p95minimum"], "hi": x["p95maximum"]})
    o = pd.DataFrame(R); o["w"] = (o.made - o.t0) / 864e5; o["floor"] = floor(o.lat.values, o.lon.values, o.box.values); o.to_parquet(D / ("official_full.parquet" if full else "official.parquet")); return o


def exam_rows(full=False):
    """The official versions as rows for our model: counts so far, size and start values are those in the official file itself."""
    o = pd.read_parquet(D / ("official_full.parquet" if full else "official.parquet")); o["w"] = (o.start - o.t0) / 864e5; o["s"] = o.s.replace({31: 30, 366: 365}); o["time"] = pd.to_datetime(o.t0, unit="ms")
    o = o[(o.box != "world") & (o.time >= "2025-01-01") & o.M.between(3, 6) & (o.M >= o.floor) & o.s.isin(SPAN) & (o.w > 0) & (o.made - o.start < 36e5) & o.a0.notna()].drop_duplicates(["id", "made", "s", "M"]).reset_index(drop=True)
    for q in ("n3", "n4", "n5"): o[q] = o[q].astype(float)
    p, c = o.p.fillna(1.), o.c.fillna(.018); p = p.where((p - 1).abs() > 1e-6, 1.000001); o["b"] = o.b.fillna(1.); o["e"] = law(o.a0, o.b, p, c, o.m, o.M, o.w, o.w + o.s)
    for M in (3, 4): o[f"x{M}"] = law(o.a0, o.b, p, c, o.m, M, 0, o.w)
    return o


def places(o, c):
    """What was known of each place before the quake; c may run on, only quakes from before each main quake are used."""
    u = o.drop_duplicates("id").sort_values("t0").reset_index(drop=True); u["d"] = (u.time - pd.Timestamp("2000-01-01")) / pd.Timedelta(days=1)
    m = mains(c, 365.); g = nearest(m, generic()); r = rows(m, c, g); first = r[(r.w == WAIT[0]) & (r.s == 30)]; P = pd.DataFrame(dict(d=m.d, lat=m.latitude, lon=m.longitude, depth=m.depth.clip(0)))
    for M in (3, 4): t = first[first.M == M].set_index("k"); P[f"o{M}"] = t.y.reindex(P.index).fillna(0); P[f"e{M}"] = t.e.reindex(P.index).fillna(0)
    out = []
    for q in u.itertuples():
        T = P[P.d < q.d - 31]; T = pd.concat([T, pd.DataFrame([dict(d=q.d, lat=q.lat, lon=q.lon, depth=q.depth, o3=0, e3=0, o4=0, e4=0)])], ignore_index=True); out.append({"id": q.id, **before(c[c.d < q.d - 1e-6], q.lat, q.lon, q.d, q.m, q.depth), **past(T, len(T) - 1)})
    return pd.DataFrame(out)


def ready(o, f):
    """Same columns as the training table."""
    z = o.merge(f, on="id"); z["k"] = z.id; z["dM"] = z.m - z.M; z["le"] = np.log(z.e); fl = z.floor.values; early = z.w.values < .1
    n = np.where(fl == 3, z.n3, np.where(fl == 4, z.n4, z.n5)); x = np.where(fl == 3, z.x3, np.where(fl == 4, z.x4, z.x4 * .1)); z["lx"] = np.log(x + 1e-3); z["rel"] = np.log((n + .5) / (x + .5)); z["a"] = z.a0
    z["pb"], _ = bayes(z.e, np.where(early, 0, n), np.where(early, 0, x), z.sig); z["pb"] = z.pb.clip(1e-5, 1 - 1e-5); z["lpb"] = logit(z.pb)
    for q in ("n3", "n4", "n5", "rel", "lx"): z[q] = np.where(early, np.nan, z[q].astype(float))
    z["po"] = z.po.clip(1e-5, 1 - 1e-5); return z


def twin():
    """Is our copy of the textbook the same thing as the official number?  No outcomes."""
    z = ready(exam_rows(), pd.DataFrame({"id": exam_rows().id.unique()})); d = z.lpb - logit(z.po); print(len(z), z.id.nunique(), "| copy minus official in log-odds: median", round(d.median(), 3), "middle 80%", d.quantile([.1, .9]).round(2).tolist(), "| correlation", round(np.corrcoef(z.lpb, logit(z.po))[0, 1], 3)); print(z.assign(d=d, e=z.w < .1).groupby(["e", "M"]).d.describe()[["count", "mean", "std", "50%"]].round(2).to_string())


def train_all():
    """The model and the repair, on everything whose window was over by December 31, 2024."""
    z = table(pd.read_parquet(D / "rows.parquet"), pd.read_parquet(D / "mains.parquet")); z = z[z.time + pd.to_timedelta(z.w + z.s, unit="D") < LOCK]; return fit(z), fit_repair(z)


def freeze():
    """The model of the test, stored as text so that nobody can change it later: ledger/world2027/aftershock_model/."""
    import hashlib
    d = OUT.parents[1] / "ledger/world2027/aftershock_model"; d.mkdir(parents=True, exist_ok=True); M, rep = train_all(); h = hashlib.sha256()
    for i, q in enumerate(M): b = q.model_to_string().replace("\r\n", "\n").encode(); (d / f"model_{i}.txt").write_bytes(b); h.update(b)
    b = json.dumps(dict(features=NUM, repair_shift_deep=rep[0], repair_everyday_rate=rep[1], deep_from_km=DEEP, start="log odds of the textbook chance with update (bayes)", trained_on="US main quakes 2001 to 2024, windows over by 2024-12-31"), indent=1).encode(); (d / "settings.json").write_bytes(b); h.update(b); generic().drop(columns=["mag"]).round(4).to_csv(d / "start_values.csv", index=False, lineterminator="\n"); h.update((d / "start_values.csv").read_bytes()); print(h.hexdigest())
    import lightgbm as lgb
    N = [lgb.Booster(model_str=(d / f"model_{i}.txt").read_text()) for i in range(len(M))]; z = pd.read_parquet(D / "exam_full.parquet"); print("same answers as in the test:", float(np.abs(say(N, z) - z.p).max()))


def outcomes(o, c, end):
    """Quakes inside the forecast's own circle and window."""
    t = (c.time - pd.Timestamp("1970-01-01")) / pd.Timedelta(milliseconds=1); t = t.values; la, lo, mg = c.latitude.values, c.longitude.values, c.mag.values; y = np.full(len(o), np.nan); done = (o.end <= pd.Timestamp(end).value // 10 ** 6).values
    for (i, st, en), g in o[done].groupby(["id", "start", "end"]):
        a, b = np.searchsorted(t, [st, en]); r = km(g.clat.iat[0], g.clon.iat[0], la[a:b], lo[a:b]) <= g.R.iat[0]; m = mg[a:b][r]; y[g.index] = [(m >= M - .05).sum() for M in g.M]
    return y


def exam(end="2026-12-22", full=False):
    """The one look.  Claims: research/aftershock/PLAN.md"""
    c = catalog(pd.Timestamp(end)); o = exam_rows(full); r = pd.read_parquet(D / "record.parquet") if full else None; o = o[o.id.isin(r.id)].reset_index(drop=True) if full else o; f = places(o, c); z = ready(o, f); M, rep = train_all(); z["p"] = say(M, z); z["fix"] = repaired(z.assign(n3=o.n3.reindex(z.index), n4=o.n4.reindex(z.index), n5=o.n5.reindex(z.index)), *rep); z["y"] = outcomes(z, c, end); z.to_parquet(D / ("exam_full.parquet" if full else "exam.parquet")); z = z[z.y.notna()].copy(); z["hit"] = (z.y > 0).astype(int); z["we"] = 1 / z.groupby("k").k.transform("size")
    rng = np.random.default_rng(11); u = z.drop_duplicates("id")[["id", "box"]]; swap = {}
    for _, g in u.groupby("box"): swap |= dict(zip(g.id, rng.permutation(g.id.values)))
    PL = ["depth", "rate3_25", "rate3_100", "rate4_25", "rate4_100", "swarm3", "swarm4", "rich3", "rich4", "known"]; ff = f.merge(o.drop_duplicates("id")[["id", "depth"]], on="id").set_index("id"); w = z.copy()
    for q in PL: w[q] = w.id.map(swap).map(ff[q]).values
    z["placebo"] = say(M, w); po, p, fx, pl = (z[q].values for q in ("po", "p", "fix", "placebo")); avg = lambda v, g=slice(None): float(np.average(np.asarray(v)[g], weights=z.we.values[g])); deep = z.depth.values >= DEEP; R = {"quakes": int(z.k.nunique()), "rows": len(z), "to": end, "repair": rep}
    R["C1 ours against official"] = compare(z, p, po); R["C2 repair against official"] = compare(z, fx, po); R["C3 deep"] = dict(quakes=int(z.k[deep].nunique()), said=avg(po, deep), came=avg(z.hit, deep), ours=avg(p, deep)); low = ~deep & (po < .03) & (po >= .001); R["C4 low, shallow"] = dict(rows=int(low.sum()), quakes=int(z.k[low].nunique()), said=float(po[low].mean()), came=float(z.hit.values[low].mean()), ours=float(p[low].mean()))
    hi = po >= .6; R["C5 high"] = dict(rows=int(hi.sum()), quakes=int(z.k[hi].nunique()), said=float(po[hi].mean()), came=float(z.hit.values[hi].mean()), ours=float(p[hi].mean())); R["C6 all"] = dict(official=avg(po), ours=avg(p), came=avg(z.hit)); R["C7 placebo against official"] = compare(z, pl, po)
    R["ours against repair"] = compare(z, p, fx); R["ours against our copy of the textbook"] = compare(z, p, z.pb.values); q = z.assign(k=z.box + z.time.dt.to_period("Q").astype(str)); R["by place and quarter"] = [int(q.k.nunique()), compare(q, p, po), compare(q, fx, po)]
    for n, col in (("wait", z.w.round(0).clip(upper=30) if False else pd.cut(z.w, [0, .1, .5, 2, 5, 10, 20, 60]).astype(str)), ("span", z.s), ("size", z.M), ("box", z.box), ("year", z.time.dt.year), ("model", z.model.str[:12]), ("deep", pd.Series(deep, z.index))): R[f"by {n}"] = {str(v): [int(g.k.nunique()), round(float(g.hit.mean()), 4), compare(g, p[col.values == v], po[col.values == v]), compare(g, fx[col.values == v], po[col.values == v])] for v, g in z.groupby(col.values)}
    y = z.y.values; R["official 95% range holds"] = {str(k): [len(g), round(float(((g.y >= g.lo) & (g.y <= g.hi)).mean()), 3), round(float((g.y > g.hi).mean()), 3), round(float((g.y < g.lo).mean()), 3)] for k, g in z[z.M == z.floor].groupby("s")}
    (OUT / ("results_exam_full.json" if full else "results_exam.json")).write_text(json.dumps(R, indent=1, default=float), encoding="utf8"); print(json.dumps(R, indent=1, default=float)); print("official"); print(steps(z, po).to_string()); print("ours"); print(steps(z, p).to_string())


if __name__ == "__main__" and sys.argv[1:2] == ["official"]:
    o = official(); u = o.drop_duplicates(["id", "made"]); print(o.id.nunique(), "quakes", len(u), "versions"); print(u.model.value_counts().to_string()); print(u.template.value_counts().to_string()); print(u.box.value_counts().to_dict()); print(u.drop_duplicates("id").assign(r=lambda q: radius(q.m)).sort_values("m")[["m", "R", "r"]].iloc[::18].to_string()); print(o[(o.s == 7)].groupby("M").po.describe().round(4).to_string()); print(u.w.describe().round(2).to_dict())
if __name__ == "__main__" and sys.argv[1:2] == ["panel"]: panel()
if __name__ == "__main__" and sys.argv[1:2] == ["twin"]: twin()
if __name__ == "__main__" and sys.argv[1:] == ["freeze"]: freeze()
if __name__ == "__main__" and sys.argv[1:] == ["exam"]: exam()
if __name__ == "__main__" and sys.argv[1:] == ["exam", "full"]: official(True); exam(full=True)          # the repeat on the complete record
if __name__ == "__main__" and sys.argv[1:2] == ["dev"]: dev(*sys.argv[2:])
if __name__ == "__main__" and sys.argv[1:] == ["generic"]:
    g = generic(); print(len(g)); print(g.groupby(["regime", "a", "b", "p", "c", "s"]).agg(n=("lat", "size"), lat=("lat", "median"), lon=("lon", "median"), dmin=("depth", "min"), dmax=("depth", "max")).to_string())
