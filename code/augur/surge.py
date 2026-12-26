"""F340: the ride costs too much right now. Does waiting help?   python -m augur.surge usual | load 2025-01 | practice
Source: New York City Taxi and Limousine Commission, trip records, monthly files."""
import json, sys
from pathlib import Path
from .paths import DATA

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

D = DATA / "surge"; RAW = D / "raw"; PRACTICE = ["2025-01", "2025-04", "2025-07", "2025-10"]; EXAM = ["2026-01", "2026-04", "2026-07", "2026-09"]
MI = np.array([.5, .75, 1, 1.25, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 12, 15, 20, 30]); MN = np.array([0, 4, 6, 8, 10, 12, 15, 18, 22, 26, 30, 36, 43, 52, 65, 85, 120, 400])
COLS = ["hvfhs_license_num", "request_datetime", "pickup_datetime", "PULocationID", "DOLocationID", "trip_miles", "trip_time", "base_passenger_fare", "driver_pay", "shared_request_flag", "wav_request_flag"]


def zones():
    return pd.read_csv(RAW / "zones.csv", keep_default_na=False).set_index("LocationID").Borough


def raw(m):
    """Rides of month m, one part of the file at a time: company (0 Uber, 1 Lyft), minute of the request, zones, miles, minutes, fare, wait."""
    f = pq.ParquetFile(RAW / f"fhvhv_{m}.parquet"); t0 = pd.Timestamp(m + "-01"); O = []
    for j in range(f.num_row_groups):
        t = f.read_row_group(j, columns=COLS).to_pandas(); t = t[(t.shared_request_flag == "N") & (t.wav_request_flag != "Y") & t.trip_miles.between(.5, 29.99) & t.trip_time.between(60, 4 * 3600) & (t.base_passenger_fare > 2)]
        O.append(pd.DataFrame({"co": (t.hvfhs_license_num == "HV0005").astype("int8"), "s": ((t.request_datetime - t0).dt.total_seconds()).astype("int32"), "pu": t.PULocationID.astype("int16"), "do": t.DOLocationID.astype("int16"), "mi": t.trip_miles.astype("float32"), "mn": (t.trip_time / 60).astype("float32"), "fare": t.base_passenger_fare.astype("float32"), "pay": t.driver_pay.astype("float32"), "wait": ((t.pickup_datetime - t.request_datetime).dt.total_seconds() / 60).astype("float32")}))
    return pd.concat(O, ignore_index=True)


def cell(t, B):
    a = np.searchsorted(MI, t.mi, "right") - 1; b = np.searchsorted(MN, t.mn, "right") - 1; n = {k: i for i, k in enumerate(sorted(B.unique()))}; z = B.map(n); p = z.reindex(t.pu).fillna(0).values.astype(int); d = z.reindex(t["do"]).fillna(0).values.astype(int)
    return t.co.values.astype(int) * 10000 + a * 100 + b, t.co.values.astype(int) * 10000 + p * 100 + d


def shape(t):
    """Where a ride lies inside its cell: the fare per cell is for the cell's middle, so scale by miles and minutes."""
    return .45 * np.log(t.mi) + .45 * np.log(t.mn)


def usual(ms=PRACTICE, share=.15):
    """The usual fare: median by company, length and duration, then a factor for each pair of boroughs. Fitted on practice months only."""
    B = zones(); t = pd.concat([raw(m).sample(frac=share, random_state=1) for m in ms], ignore_index=True); a, b = cell(t, B); y = np.log(t.fare) - shape(t); f2 = pd.Series(0., pd.unique(b))
    for _ in range(4): f1 = (y - pd.Series(b).map(f2).values).groupby(a).median(); f2 = (y - pd.Series(a).map(f1).values).groupby(b).median()
    e = y - pd.Series(a).map(f1).values - pd.Series(b).map(f2).values; json.dump({"f1": {int(k): float(v) for k, v in f1.items()}, "f2": {int(k): float(v) for k, v in f2.items()}, "spread": [float(q) for q in np.percentile(e, [5, 25, 50, 75, 95])]}, open(D / "usual.json", "w")); return np.exp(np.percentile(e, [5, 25, 50, 75, 95]))


def load(m):
    u = json.load(open(D / "usual.json")); f1, f2 = ({int(k): v for k, v in u[x].items()} for x in ("f1", "f2")); B = zones(); t = raw(m); a, b = cell(t, B); e = shape(t) + pd.Series(a).map(f1).values + pd.Series(b).map(f2).fillna(0).values; t["usual"] = np.exp(e).astype("float32"); t["level"] = (t.fare / t.usual).astype("float32"); t = t[t.level.between(.2, 8)]
    r = np.random.default_rng(int(m.replace("-", ""))); t["half"] = r.integers(0, 2, len(t)).astype("int8"); (D / "p").mkdir(exist_ok=True); t.sort_values(["pu", "s"]).to_parquet(D / f"p/{m}.parquet"); return len(t)



def grid(m, bin=5):
    """Median level by company, zone and 5 minutes: all rides, and the two random halves apart. Shape (2, 266, bins)."""
    f = D / f"g/{m}_{bin}.npz"
    if f.exists(): z = np.load(f); return {k: z[k] for k in z.files}
    t = pd.read_parquet(D / f"p/{m}.parquet", columns=["co", "s", "pu", "level", "half"]); n = int(pd.Period(m).days_in_month * 1440 / bin); t = t[(t.s >= 0) & (t.s < n * bin * 60)]; k = t.co.values.astype("int64") * 266 * n + t.pu.values.astype("int64") * n + t.s.values // (bin * 60); G = {}
    for name, w in (("all", slice(None)), ("a", t.half.values == 0), ("b", t.half.values == 1)):
        x = pd.DataFrame({"k": k[w], "v": t.level.values[w]}).groupby("k").v.agg(["median", "size"]); v = np.full(2 * 266 * n, np.nan, "float32"); c = np.zeros(2 * 266 * n, "int16"); v[x.index] = x["median"]; c[x.index] = x["size"].clip(upper=30000); G[name] = v.reshape(2, 266, n); G["n" + name] = c.reshape(2, 266, n)
    f.parent.mkdir(exist_ok=True); np.savez(f, **G); return G


LAG = [0, 1, 2, 3, 4, 6, 9, 12, 18, 24]      # in steps of 5 minutes


def week(m, n, bin=5):
    """Hour of the week (0 = Monday midnight) of each bin."""
    d0 = pd.Timestamp(m + "-01").dayofweek; return (d0 * 24 + np.arange(n) * bin // 60) % 168


def base(ms=PRACTICE):
    """What is usual for a zone and hour of the week: median level of the practice months, drawn to the zone's own median when rare."""
    f = D / "base.npy"
    if f.exists(): return np.load(f)
    G = [(grid(m), m) for m in ms]; O = np.full((2, 266, 168), np.nan, "float32")
    for co in (0, 1):
        V = np.concatenate([np.where(g["nall"][co] >= 3, g["all"][co], np.nan) for g, m in G], 1); W = np.concatenate([week(m, g["all"].shape[2]) for g, m in G]); z = np.nanmedian(V, 1)
        for h in range(168): v = V[:, W == h]; k = np.isfinite(v).sum(1); O[co, :, h] = (np.nan_to_num(np.nanmedian(v, 1)) * k + np.nan_to_num(z) * 30) / (k + 30)
        O[co][~np.isfinite(z)] = np.nan
    np.save(f, O); return O


def rel(m, bin=5):
    """The grid divided by what is usual there at that hour of the week."""
    G = dict(grid(m, bin)); W = week(m, G["all"].shape[2], bin); B = base()[:, :, W]
    f = np.array([np.nanmedian(np.where(G["nall"][c] >= 5, G["all"][c] / B[c], np.nan)) for c in (0, 1)])[:, None, None]      # the month's own ordinary price, so that a price rise from year to year is not taken for a surge
    for k in ("all", "a", "b"): G[k] = G[k] / B / f
    return G


def after(ms, co=0, lo=1.25, hi=99, least=5, hours=None, what="rel"):
    """Question A with the honest split: a high price is picked by one half of the rides, everything is measured with the other half. Change = later price over the price now."""
    O = {l: [] for l in LAG}
    for m in ms:
        G = rel(m) if what == "rel" else grid(m); W = week(m, G["all"].shape[2]) % 24
        for A, B in (("a", "b"), ("b", "a")):
            a, na, b, nb = G[A][co], G["n" + A][co], G[B][co], G["n" + B][co]; z, i = np.nonzero((na >= least) & (nb >= least) & (a >= lo) & (a < hi)); k = i < a.shape[1] - 24
            if hours is not None: k &= np.isin(W[i], hours)
            z, i = z[k], i[k]
            for l in LAG: v = np.where(nb[z, i + l] >= least, b[z, i + l], np.nan); O[l].append(np.stack([v, v / b[z, i]]))
    R = {}
    for l, x in O.items():
        v, r = np.concatenate(x, 1); r = r[np.isfinite(r)]; R[5 * l] = dict(n=len(r), level=round(float(np.nanmedian(v)), 3), change=round(float(np.median(r)), 3), down10=round(float((r <= .9).mean()), 3), down20=round(float((r <= .8).mean()), 3), up10=round(float((r >= 1.1).mean()), 3))
    return R


def neighbours():
    """Zones that share a border, read from the city's shape file (records of polygons), and the distance between their middles in miles."""
    import struct, zipfile, io
    f = D / "near.json"
    if f.exists(): return {int(k): v for k, v in json.load(open(f)).items()}
    z = zipfile.ZipFile(RAW / "zones.zip"); n = {Path(x).suffix: x for x in z.namelist()}; b = z.read(n[".shp"]); d = z.read(n[".dbf"]); cnt, hl, rl = struct.unpack("<xxxxIHH", d[:12]); F = []; o = 32; at = 1
    while d[o] != 13: F.append((d[o:o + 11].split(b"\0")[0].decode(), at, d[o + 16])); at += d[o + 16]; o += 32
    _, c, w = next(x for x in F if x[0] == "LocationID"); ids = [int(float(d[hl + i * rl + c:hl + i * rl + c + w])) for i in range(cnt)]; P = {}; o = 100
    for i in range(cnt): L = struct.unpack(">i", b[o + 4:o + 8])[0] * 2; r = b[o + 8:o + 8 + L]; np_, nq = struct.unpack("<ii", r[36:44]); P.setdefault(ids[i], []).append(np.frombuffer(r, "<f8", nq * 2, 44 + 4 * np_).reshape(-1, 2)); o += 8 + L
    P = {k: np.concatenate(v) for k, v in P.items()}; S = {k: set(map(tuple, np.round(v / 5).astype(int))) for k, v in P.items()}; mid = {k: (v.min(0) + v.max(0)) / 2 for k, v in P.items()}; O = {k: {j: round(float(np.hypot(*(mid[k] - mid[j])) / 5280), 2) for j in P if j != k and len(S[k] & S[j]) >= 2} for k in P}; json.dump(O, open(f, "w")); return O


def walk(ms, co=0, lo=1.25, hi=99, least=5, far=1.0):
    """Question C: a high price here (picked by one half). Price in the best neighbouring zone within `far` miles, picked by the same half, measured with the other half, for the same trip."""
    N = neighbours(); r = []; n = 0
    for m in ms:
        G = grid(m); Rl = rel(m)
        for A, B in (("a", "b"), ("b", "a")):
            a, na, b, nb, q = G[A][co], G["n" + A][co], G[B][co], G["n" + B][co], Rl[A][co]
            for z, nn in N.items():
                nn = [int(j) for j, d in nn.items() if d <= far]
                if not nn: continue
                i = np.nonzero((na[z] >= least) & (nb[z] >= least) & (q[z] >= lo) & (q[z] < hi))[0]; x = np.where((na[nn][:, i] >= least) & (nb[nn][:, i] >= least), a[nn][:, i], np.inf); k = np.isfinite(x).any(0); n += len(i); i, x = i[k], x[:, k]
                if len(i): j = np.array(nn)[x.argmin(0)]; r.append(b[j, i] / b[z, i])
    r = np.concatenate(r); return dict(high=n, n=len(r), change=round(float(np.median(r)), 3), down10=round(float((r <= .9).mean()), 3), down20=round(float((r <= .8).mean()), 3), up=round(float((r > 1).mean()), 3))


def other(ms, least=5, bins=(("ordinary", .9, 1.1), ("1.25", 1.25, 1.5), ("1.5", 1.5, 99))):
    """Question D: the same zone, the same 5 minutes. Price of the other company for the same ordinary trip, the dearer one picked by one half of the rides and measured with the other. Returned by the price at the company where you look first."""
    u = json.load(open(D / "usual.json")); f1 = {int(k): v for k, v in u["f1"].items()}; f2 = {int(k): v for k, v in u["f2"].items()}; B = zones(); n = {k: i for i, k in enumerate(sorted(B.unique()))}; W = 5 * 100 + 6      # 2 to 2.5 miles, 15 to 18 minutes
    q = np.array([[f1.get(c * 10000 + W, np.nan) + f2.get(c * 10000 + n.get(B.get(z), 0) * 101, 0) for z in range(266)] for c in (0, 1)]); ratio = np.exp(q[1] - q[0]); O = {}; keep = []
    for m in ms:
        G = grid(m); R = rel(m)
        for A, H in (("a", "b"), ("b", "a")):
            ok = (np.minimum(G["n" + A], G["n" + H]) >= least).all(0); z, i = np.nonzero(ok); pa = G[A][1][z, i] * ratio[z] / G[A][0][z, i]; ph = G[H][1][z, i] * ratio[z] / G[H][0][z, i]; keep.append((pa, ph, R[A][0][z, i], R[A][1][z, i]))
    pa, ph, ru, rl = (np.concatenate(x) for x in zip(*keep)); f = lambda w, r: dict(n=int(w.sum()), other_over_this=round(float(np.median(r[w])), 3), other10=round(float((r[w] <= .9).mean()), 3), other20=round(float((r[w] <= .8).mean()), 3)); X = {"Uber": (ru, ph), "Lyft": (rl, 1 / ph)}
    O["ratio Lyft over Uber, ordinary"] = {k: round(float(np.nanmedian(ratio[[z for z in range(266) if B.get(z) == k]])), 3) for k in ("Manhattan", "Brooklyn", "Queens", "Bronx")}; O["all"] = f(np.ones(len(ph), bool), ph); O["lyft cheaper 10"] = round(float((ph <= .9).mean()), 3); O["uber cheaper 10"] = round(float((ph >= 1 / .9).mean()), 3)
    for c, (r, o) in X.items(): O[c] = {t: f((r >= l) & (r < h), o) for t, l, h in bins}
    return O


def table(ms, N=None):
    """Rows for the forecast: company, zone, 5 minutes with a price now; what is known now; the price 15 and 30 minutes later."""
    N = N or neighbours(); O = []
    for m in ms:
        R = rel(m); G = grid(m); T = R["all"].shape[2]; W = week(m, T)
        L = np.where(G["nall"] >= 5, np.log(R["all"]), np.nan); L[~np.isfinite(L)] = np.nan; city = np.nanmedian(L, 1)
        for co in (0, 1):
            z, i = np.nonzero(np.isfinite(L[co])); k = (i >= 12) & (i < T - 6); z, i = z[k], i[k]; nb = np.full_like(L[co], np.nan)
            for a_, x in N.items():
                j = [int(v) for v, d in x.items() if d <= 1.5]
                if j: nb[a_] = np.nanmean(L[co][j], 0)
            d = {"now": L[co][z, i], **{f"b{l}": L[co][z, i - l] for l in (1, 2, 3, 6, 12)}, "near": nb[z, i], "near3": nb[z, i - 3], "city": city[co][i], "city3": city[co][i - 3], "city12": city[co][i - 12], "oth": L[1 - co][z, i], "n": G["nall"][co][z, i], "ntrend": G["nall"][co][z, i] / np.maximum(1, G["nall"][co][z, i - 6]), "hour": W[i] % 24, "dow": W[i] // 24, "co": np.full(len(z), co), "zone": z, "y15": L[co][z, i + 3], "y30": L[co][z, i + 6], "day": i // 288 + 100 * int(m[5:]) + 10000 * int(m[2:4])}; O.append(pd.DataFrame({k_: v.astype("float32") for k_, v in d.items()}))
    return pd.concat(O, ignore_index=True)


def predict(tr, te, y="y15", high=np.log(1.25)):
    """Question F: absolute error of the log price later, among prices that are high now. Rulers: as now; usual again."""
    import lightgbm as lgb
    c = [x for x in tr.columns if x not in ("y15", "y30", "day")]; k = tr[y].notna() & (tr.now > np.log(1.1)); m = lgb.train({"objective": "l1", "learning_rate": .05, "num_leaves": 31, "min_data_in_leaf": 500, "num_threads": 2, "verbose": -1, "seed": 1}, lgb.Dataset(tr.loc[k, c], tr.loc[k, y]), 300)
    e = te[te[y].notna() & (te.now >= high)]; p = m.predict(e[c]); E = {"as now": abs(e[y] - e.now), "usual": abs(e[y]), "ours": abs(e[y] - p)}; r = np.random.default_rng(1); u, v = np.unique(e.day, return_inverse=True); S = {k_: np.bincount(v, x) for k_, x in E.items()}; W = r.multinomial(len(u), np.ones(len(u)) / len(u), 2000)
    drop = p - e.now; q = pd.cut(np.exp(drop), [0, .7, .8, .9, .95, 1, 9]); return dict(n=len(e), error={k_: round(float(x.mean()), 4) for k_, x in E.items()}, **{"gain against " + k_: [round(100 * float(1 - S["ours"].sum() / S[k_].sum()), 1), *(round(100 * float(t), 1) for t in np.percentile(1 - (W @ S["ours"]) / (W @ S[k_]), [2.5, 97.5]))] for k_ in ("as now", "usual")}, by_forecast=[[str(i), int(g[0]), round(float(g[1]), 3), round(float(g[2]), 3)] for i, g in zip(pd.Series(drop).groupby(q).size().index, zip(pd.Series(drop).groupby(q).size(), np.exp(pd.Series(drop).groupby(q).median()), np.exp(pd.Series((e[y] - e.now).values).groupby(q).median())))], top=dict(sorted(zip(c, m.feature_importance("gain").round().tolist()), key=lambda x: -x[1])[:8]))


def taxi(ms, least=20):
    """Question E: what the rider pays before tip and tolls, yellow taxi (metered, picked up in the street) against app, for the same two zones, the same three hours of the day, workday or weekend. By the app's zone price against usual."""
    O = []
    for m in ms:
        t0 = pd.Timestamp(m + "-01"); y = pd.read_parquet(RAW / f"yellow_{m}.parquet"); c = {k.lower(): k for k in y.columns}; y = y[y[c["payment_type"]].isin([1, 2]) & (y[c["ratecodeid"]] != 5)]
        tot = y[c["total_amount"]] - y[c["tip_amount"]] - y[c["tolls_amount"]]; w = y[c["tpep_pickup_datetime"]]; y = pd.DataFrame({"pu": y[c["pulocationid"]], "do": y[c["dolocationid"]], "h": w.dt.hour // 3, "we": w.dt.dayofweek >= 5, "tot": tot}); y = y[(y.tot > 3) & (y.tot < 400) & (y.pu < 264) & (y["do"] < 264)]; g = y.groupby(["pu", "do", "h", "we"]).tot.agg(["median", "size"]); g = g[g["size"] >= least]["median"].rename("taxi").reset_index()
        R = rel(m)["all"]; n = grid(m)["nall"]; f = pq.ParquetFile(RAW / f"fhvhv_{m}.parquet"); C = ["hvfhs_license_num", "request_datetime", "PULocationID", "DOLocationID", "base_passenger_fare", "bcf", "sales_tax", "congestion_surcharge", "airport_fee", "cbd_congestion_fee", "shared_request_flag", "wav_request_flag"]
        for j in range(f.num_row_groups):
            t = f.read_row_group(j, columns=C).to_pandas(); t = t[(t.shared_request_flag == "N") & (t.wav_request_flag != "Y")]; q = t.request_datetime; s = (q - t0).dt.total_seconds() // 300; ok = (s >= 0) & (s < R.shape[2]); t, q, s = t[ok], q[ok], s[ok].astype(int); x = pd.DataFrame({"co": (t.hvfhs_license_num == "HV0005").astype(int), "pu": t.PULocationID, "do": t.DOLocationID, "h": q.dt.hour // 3, "we": q.dt.dayofweek >= 5, "app": t[["base_passenger_fare", "bcf", "sales_tax", "congestion_surcharge", "airport_fee", "cbd_congestion_fee"]].fillna(0).sum(axis=1)}); x["r"] = np.where(n[x.co, x.pu, s] >= 5, R[x.co, x.pu, s], np.nan)
            x = x[np.isfinite(x.r)].merge(g, on=["pu", "do", "h", "we"]); x["q"] = x.app / x.taxi; O.append(x[["co", "pu", "do", "r", "q"]].astype("float32"))
    x = pd.concat(O, ignore_index=True); B = zones(); man = set(B.index[B == "Manhattan"]); x["trip"] = np.where(x.pu.isin([132, 138]), "from JFK or LaGuardia", np.where(x.pu.isin(man) & x["do"].isin([132, 138]), "Manhattan to JFK or LaGuardia", np.where(x.pu.isin(man) & x["do"].isin(man), "inside Manhattan", "other"))); x["price"] = pd.cut(x.r, [0, .9, 1.1, 1.25, 1.5, 99], labels=["under .9", "ordinary", "1.1-1.25", "1.25-1.5", "1.5 and more"])
    return {("Lyft" if c else "Uber"): {t: {str(k): [int(len(v)), round(float(v.q.median()), 3), round(float((v.q > 1).mean()), 3)] for k, v in g.groupby("price", observed=True)} for t, g in d.groupby("trip")} for c, d in x.groupby("co")}


def everything(m):
    """All questions but the forecast for one month (or a list of months)."""
    ms = [m] if isinstance(m, str) else m; o = {}
    for co, c in ((0, "Uber"), (1, "Lyft")): o[c] = {t: after(ms, co, l, h) for t, l, h in (("1.25", 1.25, 1.5), ("1.5", 1.5, 2), ("2", 2, 99))}; o[c]["walk 1.25"] = walk(ms, co, 1.25)
    o["other"] = other(ms); o["taxi"] = taxi(ms); return o


def practice():
    o = {m: everything(m) for m in PRACTICE}; o["all"] = everything(PRACTICE); tr, te = table(PRACTICE[:3]), table(PRACTICE[3:]); o["forecast"] = {y: predict(tr, te, y) for y in ("y15", "y30")}; Path("research/surge/practice.json").write_text(json.dumps(o, indent=1), encoding="utf8"); return o


def show(o):
    for m, x in o.items():
        if m == "forecast": [print(y, {k: v for k, v in q.items() if k not in ("by_forecast", "top")}) for y, q in x.items()]; continue
        if m == "claims": print(x); continue
        print("==", m)
        for c in ("Uber", "Lyft"): [print(c, t, {l: (v["n"], v["level"], v["change"], v["down10"], v["down20"], v["up10"]) for l, v in x[c][t].items() if int(l) in (0, 5, 15, 30, 60, 120)}) for t in ("1.25", "1.5", "2")]; print(c, "walk", x[c]["walk 1.25"])
        print({k: v for k, v in x["other"].items()}); print({c: {t: {k: v[1:] for k, v in g.items() if k != "under .9"} for t, g in d.items() if t != "other"} for c, d in x["taxi"].items()})


def exam():
    """Once: January, April, July and September 2026. What is usual comes from the practice months."""
    o = {m: everything(m) for m in EXAM}; A = o["all"] = everything(EXAM); tr, te = table(PRACTICE), table(EXAM); f = o["forecast"] = {y: predict(tr, te, y) for y in ("y15", "y30")}; ev = lambda g: bool(all(g(o[m]) for m in EXAM)); C = {}; w = lambda x, c, t, l, k: x[c][t][l][k]
    C[1] = ev(lambda x: .94 <= w(x, "Uber", "1.25", 15, "change") <= .98 and .89 <= w(x, "Uber", "1.25", 60, "change") <= .96); C[2] = ev(lambda x: w(x, "Uber", "1.25", 15, "down10") <= .42 and w(x, "Uber", "1.25", 15, "up10") >= .15)
    C[3] = .75 <= w(A, "Uber", "1.5", 60, "change") <= .88 and w(A, "Uber", "1.5", 120, "change") <= .82; C[4] = w(A, "Uber", "2", 60, "change") <= .80 and w(A, "Uber", "2", 120, "change") <= .65; C[5] = ev(lambda x: .88 <= x["Uber"]["walk 1.25"]["change"] <= .97 and x["Uber"]["walk 1.25"]["down10"] >= .35)
    C[6] = ev(lambda x: x["other"]["Uber"]["1.25"]["other10"] >= .70 and .35 <= x["other"]["Uber"]["ordinary"]["other10"] <= .62); C[7] = A["other"]["Lyft"]["1.25"]["other10"] <= .30; T = lambda x, c, t, k: x["taxi"][c][t][k]
    C[8] = ev(lambda x: 1.25 <= T(x, "Uber", "inside Manhattan", "ordinary")[1] <= 1.55 and T(x, "Uber", "inside Manhattan", "ordinary")[2] >= .85 and 1.08 <= T(x, "Lyft", "inside Manhattan", "ordinary")[1] <= 1.30); C[9] = ev(lambda x: T(x, "Uber", "inside Manhattan", "1.25-1.5")[1] >= 1.7 and T(x, "Uber", "inside Manhattan", "1.25-1.5")[2] >= .95); C[10] = ev(lambda x: 1.05 <= T(x, "Uber", "from JFK or LaGuardia", "ordinary")[1] <= 1.25)
    C[11] = f["y15"]["gain against as now"][0] >= 25 and f["y15"]["gain against usual"][0] >= 15 and f["y15"]["gain against usual"][1] > 0 and f["y30"]["gain against as now"][0] >= 30 and f["y30"]["gain against usual"][0] >= 12 and f["y30"]["gain against usual"][1] > 0
    o["claims"] = {k: bool(v) for k, v in C.items()}; Path("research/surge/exam.json").write_text(json.dumps(o, indent=1), encoding="utf8"); return o

if __name__ == "__main__":
    if sys.argv[1] == "usual": print(usual().round(2))
    if sys.argv[1] == "load":
        for m in sys.argv[2:]: print(m, load(m), flush=True)
    if sys.argv[1] == "practice": show(practice())
    if sys.argv[1] == "exam": show(exam())
